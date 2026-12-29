# Product Writing

## Define Voice and Terminology

1. Start with the audience, the task, and the product's approved language or research. Review representative strings across visible labels, accessible names, and recovery messages. Treat inferred language preferences as proposals.
2. Record two to four stable voice principles in the [project design contract](../../templates/DESIGN.md). For each, name the writing behavior and give a use and avoid example from the same situation. Make the rule specific enough to choose between two drafts.
3. Record one canonical term per entity, action or outcome. State what it means, which aliases to avoid and any locale, platform or scope exception. Keep meaningful differences such as draft versus saved note and archive versus permanent delete. Use the existing term base when the project has one. Check shared components, translation keys and accessible labels before proposing a product-wide rename.

## Adapt Tone to the Situation

Keep the same vocabulary and product voice. Adjust how much detail, reassurance or emphasis the situation needs. Base that choice on the user's goal, what the system actually knows, likely emotional state, and the consequences of a wrong action.

| Situation | Tone and information to prioritize |
| :--- | :--- |
| First use or an unfamiliar step | Patient and concrete. Give the next action and any prerequisite the user needs. |
| Routine or pending action | Direct and brief. Name the task in progress. State extra constraints only when they affect the user's decision. |
| Confirmed error | Calm and specific. State the known outcome. Confirm preserved input if verified, and name an available recovery action. Give a cause only when known and useful. |
| Uncertain outcome | Precise and cautious. State what is unknown. Offer a status check or a retry only when replay is safe for the same intent. Explain any needed restriction on changing the input. |
| Success | Brief and proportional. Confirm the actual outcome and give a next step only when the user needs one. |
| Irreversible, expensive or permission-sensitive action | Sober and explicit. State the concrete consequence and the choice the user controls. |

## Review the Whole Flow

- Make a small state map with the actual system outcome, user need, message, control and accessible name for each transition. Include pending, failure, recovery and completion where relevant. Match the wording to observed behavior, especially when a request could have committed before its response failed.
- For each string, check purpose, concision, natural language and clear meaning. Include enough context that a message stands on its own, even when announced without nearby text (avoid bare `"this"`/`"that"` without a noun). Never convey error or status by color alone — pair color with text (and an icon where helpful). Keep form labels visible (never placeholder-only). Avoid idioms and plan for translation expansion (roughly +30–40% for German prose, up to 150–200% on short buttons). Preserve translation keys, interpolation tokens and live region behavior. Use real locale lengths and viewport constraints when available.
- For a larger rewrite, walk the rendered flow through its entry point. Check that the recovery control is available as described, the user's input survives when promised, and success is announced only after confirmation. Capture the actual messages and results. Distinguish an editorial review and browser verification from user comprehension research or screen-reader testing.
