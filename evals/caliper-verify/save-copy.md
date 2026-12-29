# Save Flow Copy Evaluation

This is a filled product voice and glossary for the [browser save fixture](save-retry.cjs). Apply the same [product writing workflow](../../skills/caliper-design/caliper-copy/references/product-writing.md) to the target product's actual outcomes and terminology.

## Product Voice

| Principle | Writing behavior | Use | Avoid |
| :--- | :--- | :--- | :--- |
| Direct | Name the action and the object with familiar terms. | “Save note” | “Submit entry” |
| Steady during failure | Confirm what is known about the user's work and give an actionable recovery control. | “Save failed. Your draft is still here.” with “Retry save” | “Something went wrong” with “OK” |
| Precise about outcomes | Separate a confirmed failure, an unresolved outcome and a confirmed save. | “Save status unknown. Retry to confirm this note.” | “Note saved” while the response is incomplete |

## Glossary

| Concept | Use | Avoid | Meaning |
| :--- | :--- | :--- | :--- |
| Item | note | entry, document | The text the user intends to save. |
| Unsaved work after a known failure | draft | lost content | Preserved input the user can still edit. |
| Initial action | Save note | Submit, Continue | Attempt to save the displayed note. |
| Recovery action | Retry save | Try again, Resubmit | Replay the same attempt when the result is uncertain, or try again after a known failure. |
| Confirmed result | Note saved | All set, Success! | The server acknowledged a committed result. |

## Tone by Situation

| Situation | User need and stakes | Observed copy |
| :--- | :--- | :--- |
| Save or retry is pending | Know the request is still in progress. Use a brief status and suppress another submit. | “Saving note…” |
| Failure before commit | Know the save failed and the draft survived. Keep the message calm and the draft editable. | “Save failed. Your draft is still here.” with “Retry save” |
| Response interrupted after commit | Know confirmation is missing. Keep the same payload for a safe retry. | “Save status unknown. Retry to confirm this note.” with “Retry save” |
| Confirmed success | Know the result has been saved. Keep routine completion brief. | “Note saved” |

## Rendered Verification

Run the [browser evaluation](README.md#launch-and-doctor) with `skills/caliper-design/caliper-copy/SKILL.md` as the skill file argument. Each case captures the failure, the pending retry, and the confirmed result. Keyboard Tab and Enter reach and activate both actions by their accessible names. The live status element remains present through the flow.

The original fixture used “Save could not be confirmed. Try again.” for both failures, kept “Save note” as the recovery label, and had no pending message. The updated fixture distinguishes a confirmed failed save from an interrupted acknowledgement. It keeps the draft editable after the confirmed failure, holds the original text during uncertain replay, and checks both requests used the same key and payload. An independent SQLite read observes zero rows before retry for the first case, one for the interrupted acknowledgement, and one after reopening the database for both.

The duplicate-write control deliberately returns success despite two rows. The evaluator rejects it based on the persisted result. A second negative control can replace the uncertain copy with “Note saved” in a disposable copy of the fixture. The browser assertion must reject the premature confirmation.

This is a keyboard and rendered-status check in Chrome. It leaves screen-reader announcements, translated layouts and user comprehension testing unverified.
