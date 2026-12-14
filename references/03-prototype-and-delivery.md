# Stage 6–7: Prototype Build & Delivery Packaging

Load ONLY during Stages 6–7.

## Stage 6: Choose & Build Prototype
Confirm two choices before building (reuse if already stated by the user):
1. **Prototype type:** `interactive` (runnable UI) or `static` (key page/state images).
2. **Visual standard:** Reuse an existing product UI / design system if supplied; otherwise propose 2 concrete visual directions with tradeoffs and let the user pick.

Build strictly from confirmed Stage 4 flows and Stage 5 page specs:
- Clearly mark mock/provisional data and use domain-realistic records (no lorem ipsum).
- Follow offline-safe engineering defaults: use system font stacks (no external Google Fonts/CDN links), inline SVG icons, and domain-appropriate layouts (forms, tables, drawers, status timelines—avoid decorative KPI-card boilerplate when the workflow is transactional).
- Cover agreed interactive states (Normal, Empty, Error, Permission Denied) and preserve unaffected pages during incremental edits.
- For `interactive` prototypes, execute core journeys and key exception paths and record observed results.
- For `static` prototypes, cover all agreed pages, dialogs, and states; mark `runtime`-only `AC-*` as `N/A` with a recorded `DEC-*`.

## Stage 7: Delivery Format
Confirm the delivery format:
- **Offline HTML (`offline-html`):** Requires an `interactive` prototype. If built from separate local HTML/CSS/JS/image files, bundle JS chunks into a single bundle first (no relative ES module imports) and package into one self-contained HTML file with:
  `node scripts/build-standalone.mjs --input <built-index.html> --output <standalone.html>`
  Then verify zero external or dangling relative dependencies:
  `python3 scripts/validate-standalone-html.py <file.html>`
- **Prototype Images (`images`):** Export verified images for every agreed page and state and map each file to its `PAGE-*` and `STATE-*`.

Never claim offline verification without opening and checking the actual packaged file.
