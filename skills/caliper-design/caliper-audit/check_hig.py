#!/usr/bin/env python3
"""Zero-dependency WCAG contrast & HIG tap-target checker for Caliper Audit.

Usage:
  python3 check_hig.py contrast "#8E8E93" "#FFFFFF"
  python3 check_hig.py target 32 32
  python3 check_hig.py target 32 32 --platform macos
  python3 check_hig.py batch audit.json
  python3 check_hig.py batch audit.json --details

Batch input requires a nonempty checks array:
  {
    "checks": [
      {"type": "contrast", "name": "caption-on-card", "fg": "#8E8E93", "bg": "#FFFFFF", "large": false},
      {"type": "target", "name": "close-button", "w": 32, "h": 32, "platform": "ios"}
    ]
  }
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

APPLE_ACCESSIBILITY = "https://developer.apple.com/design/human-interface-guidelines/accessibility"
WCAG_CONTRAST = "https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html"
WCAG_ENHANCED_TARGET = "https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html"
APPLE_TARGETS = {
    "ios": (44, 28),
    "ipados": (44, 28),
    "macos": (28, 20),
    "watchos": (44, 28),
    "tvos": (66, 56),
    "visionos": (60, 28),
}


def _parse_hex(value: str) -> tuple[float, float, float]:
    s = value.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6:
        raise ValueError(f"Expected #RGB or #RRGGBB hex color, got: {value!r}")
    r = int(s[0:2], 16) / 255.0
    g = int(s[2:4], 16) / 255.0
    b = int(s[4:6], 16) / 255.0
    return r, g, b


def _relative_luminance(hex_color: str) -> float:
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = _parse_hex(hex_color)
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1 = _relative_luminance(fg)
    l2 = _relative_luminance(bg)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def check_contrast(fg: str, bg: str, large: bool = False) -> tuple[bool, float, float]:
    ratio = contrast_ratio(fg, bg)
    threshold = 3.0 if large else 4.5
    return ratio >= threshold, ratio, threshold


def check_target(w: float, h: float, minimum: float = 44.0) -> bool:
    return w >= minimum and h >= minimum


def measure_target(w: float, h: float, platform: str) -> dict:
    if not all(math.isfinite(dimension) and dimension > 0 for dimension in (w, h)):
        raise ValueError("Target dimensions must be positive and finite.")
    if platform == "web":
        target, minimum = 44, None
        unit, source, section = "CSS px", WCAG_ENHANCED_TARGET, "SC 2.5.5 size guidance"
    else:
        if platform not in APPLE_TARGETS:
            raise ValueError(f"Unknown target platform: {platform!r}")
        target, minimum = APPLE_TARGETS[platform]
        unit, source, section = "pt", APPLE_ACCESSIBILITY, "Mobility"

    passes = check_target(w, h, target)
    if passes:
        classification = "meets-target"
    elif minimum is not None and not check_target(w, h, minimum):
        classification = "below-minimum"
    else:
        classification = "below-target"
    return {"platform": platform, "w": w, "h": h, "unit": unit, "target": target,
            "minimum": minimum, "pass": passes, "classification": classification,
            "source": source, "section": section}


def _run(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    cmd = argv[1]
    if cmd == "contrast" and len(argv) in (4, 5):
        large = len(argv) == 5 and argv[4] == "--large"
        ok, ratio, threshold = check_contrast(argv[2], argv[3], large=large)
        status = "PASS" if ok else "FAIL"
        print(f"Contrast Ratio: {ratio:.2f}:1 (min {threshold:.1f}:1) [{status}]")
        return 0 if ok else 1

    if cmd == "target" and len(argv) == 4:
        w, h = float(argv[2]), float(argv[3])
        ok = check_target(w, h)
        status = "PASS" if ok else "FAIL"
        print(f"Tap Target: {w:g}x{h:g} (min 44x44) [{status}]")
        return 0 if ok else 1

    if cmd == "target" and len(argv) == 6 and argv[4] == "--platform":
        result = measure_target(float(argv[2]), float(argv[3]), argv[5])
        print(json.dumps(result, indent=2))
        return 0 if result["pass"] else 1

    if cmd == "batch" and (len(argv) == 3 or (len(argv) == 4 and argv[3] == "--details")):
        payload = json.loads(Path(argv[2]).read_text(encoding="utf-8"))
        checks = payload.get("checks") if isinstance(payload, dict) else None
        if not isinstance(checks, list) or not checks:
            print("Batch input must be a JSON object with a nonempty 'checks' array.", file=sys.stderr)
            return 2
        violations: list[str] = []
        results: list[dict] = []
        for item in checks:
            ctype = item.get("type")
            name = item.get("name", "unnamed")
            if ctype == "contrast":
                ok, ratio, threshold = check_contrast(
                    item["fg"], item["bg"], bool(item.get("large", False))
                )
                if not ok:
                    violations.append(
                        f"Contrast {ratio:.2f}:1 < {threshold:.1f}:1 for {name}"
                    )
                results.append({"type": ctype, "name": name, "fg": item["fg"], "bg": item["bg"],
                                "ratio": ratio, "threshold": threshold, "pass": ok,
                                "source": WCAG_CONTRAST, "section": "SC 1.4.3"})
            elif ctype == "target":
                w, h = float(item["w"]), float(item["h"])
                if "platform" in item:
                    measured = measure_target(w, h, item["platform"])
                    if not measured["pass"]:
                        size = measured["target"]
                        violations.append(f"Target {w:g}x{h:g} < {size}x{size} {measured['unit']} for {name}")
                else:
                    measured = {"w": w, "h": h, "target": 44, "pass": check_target(w, h)}
                    if not measured["pass"]:
                        violations.append(f"Target {w:g}x{h:g} < 44x44 for {name}")
                results.append({"type": ctype, "name": name, **measured})
            else:
                raise ValueError(f"Unknown check type: {ctype!r}")
        score = max(0, 100 - 10 * len(violations))
        report = {"score": score, "checked": len(checks), "violations": violations}
        if len(argv) == 4:
            report["results"] = results
        print(json.dumps(report, indent=2))
        return 0 if not violations else 1

    print(__doc__.strip(), file=sys.stderr)
    return 2


def main(argv: list[str]) -> int:
    try:
        return _run(argv)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print(f"Invalid check input: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
