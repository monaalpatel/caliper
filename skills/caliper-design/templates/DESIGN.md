---
{
  "version": "alpha",
  "name": "Caliper project design",
  "colors": {
    "primary": "#0D6E67",
    "light": {
      "bg": "#F8F9FA",
      "surface": "#FFFFFF",
      "surface-raised": "#FFFFFF",
      "border": "rgba(17,19,24,0.08)",
      "text-primary": "#111318",
      "text-secondary": "#4B5563",
      "text-muted": "#6B7280",
      "accent": "{colors.primary}"
    },
    "dark": {
      "bg": "#0F1115",
      "surface": "#161920",
      "surface-raised": "#1E222B",
      "border": "rgba(255,255,255,0.09)",
      "text-primary": "#F4F5F7",
      "text-secondary": "#A1A8B3",
      "text-muted": "#7F8794",
      "accent": "#55D6BE"
    }
  },
  "typography": {
    "body": {
      "fontFamily": "system-ui",
      "fontSize": "16px",
      "fontWeight": 400,
      "lineHeight": 1.5
    }
  },
  "spacing": {
    "grid": "4px"
  },
  "rounded": {
    "control": "8px",
    "card": "12px"
  }
}
---
# DESIGN.md — Project Design Contract & Learned Rules

> Store this short contract at **`.caliper/DESIGN.md`**. Read it before editing UI and use **Learned Design Rules** for verified, reusable lessons and confirmed project preferences.

## 1. Product Direction

- **Product:** `<One plain sentence: what it does and for whom>`
- **Archetype:** `<Financial Ledger | Precision Instrument | Glass Utility | Warm Editorial | Developer Workbench | Calm Consumer>`
- **Character:** `<2–3 concrete adjectives — ban clean/modern/sleek/minimal/premium>`
- **World:** `<Material or environment that tints neutrals & accent>`
- **Moments:** `<1–2 places where rich color/material lives>`
- **Signature:** `<1 small product-specific detail used consistently>`

## 2. Core Tokens

Use the token values in the front matter. Select the light or dark group through the application's theme boundary. Keep content surfaces opaque and use the accent for selected chrome. Verify text on the background where it renders. Bind existing CSS variables to generated tokens at the theme boundary.

Use tabular figures for dynamic financial values. Add component and typographic tokens when the project needs a repeatable value.

## 3. Product Voice and Glossary

Keep this section brief. If the product already has a voice guide or term base, link to it and record only project-specific decisions here.

| Voice principle | How it reads | Use | Avoid |
| :--- | :--- | :--- | :--- |
| `<value the product should express>` | `<specific writing behavior>` | `<actual example>` | `<counterexample>` |

| Concept | Use | Avoid | Meaning or exception |
| :--- | :--- | :--- | :--- |
| `<entity, action, or outcome>` | `<canonical term>` | `<retired aliases>` | `<when this term applies, including locale if relevant>` |

| Situation | User need and stakes | Tone | Example |
| :--- | :--- | :--- | :--- |
| `<first use, routine task, error, uncertain result, or success>` | `<what the user needs to know or do>` | `<specific shift in register>` | `<example from the flow>` |

## 4. Learned Design Rules (Reinforcement Loop)

> **Curation rules:** Max **10** active rules per category, highest impact first. Record the date, why, and repeatable action, with an evidence or regression link where available. Merge duplicate rules and leave unconfirmed preferences as proposals.

### Visual & Layout
- **[YYYY-MM-DD] Short rule**
  Why: `<what broke or what the user corrected>`
  Do instead: `<exact repeatable action>`

### Motion & Interaction
- **[YYYY-MM-DD] Short rule**
  Why: `<what broke>`
  Do instead: `<exact repeatable action>`

### Copy & Terminology
- **[YYYY-MM-DD] Short rule**
  Why: `<what broke>`
  Do instead: `<exact repeatable action>`

### Resilience & Hooks (Do Not Break)
- **[YYYY-MM-DD] Short rule**
  Why: `<CSS hook, template token, Shadow DOM, or keyboard handler dependency>`
  Do instead: `<exact guardrail>`
