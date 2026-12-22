# Stage 6–7: Prototype Build, Packaging & Runtime Proof

Load ONLY during Stages 6–7. Once Stage 5 scope and visual choices are confirmed, execute build -> package -> static validation -> runtime smoke check -> fix loop autonomously until green (or a real blocker surfaces).

## Stage 6: Choose & Build Prototype
Confirm two choices before building (reuse if already stated by the user):
1. **Prototype type:** `interactive` (runnable UI) or `static` (key page/state images).
2. **Visual standard:** Reuse an existing product UI / design system if supplied; otherwise propose 2 concrete visual directions with tradeoffs and let the user pick.

Build strictly from confirmed Stage 4 flows and Stage 5 page specs:
- **Realistic data & zero AI slop:** Clearly mark mock/provisional data and use domain-realistic records (no lorem ipsum, no generic placeholder metrics).
- **Offline-safe engineering defaults:** Use system font stacks (no external Google Fonts/CDN links, no `preconnect` or runtime `fetch()` to remote hosts), inline SVG icons, and domain-appropriate layouts (forms, tables, drawers, status timelines—avoid decorative KPI-card boilerplate when the workflow is transactional).
- **Explicit role & state harness:** For multi-role `interactive` prototypes, include a clear demo role switcher and clean state-transition handlers covering Normal, Empty, Error, and Permission Denied states so every `ACT-*` and `AC-*` can be exercised directly.
- Preserve unaffected pages during `Incremental` edits.
- For `static` prototypes, cover all agreed pages, dialogs, and states; mark `runtime`-only `AC-*` as `N/A` with a recorded `DEC-*`.

## Stage 7: Delivery Packaging & Runtime Verification
Confirm or reuse the delivery format:

- **Offline HTML (`offline-html`):** Requires an `interactive` prototype.
  1. Package into one self-contained HTML file (idempotent for both multi-file builds and single-file sources; bundle relative ES modules first):
     `node scripts/build-standalone.mjs --input <index.html> --output <standalone.html>`
  2. Verify zero external, relative, inline-style, or network-call dependencies:
     `python3 scripts/validate-standalone-html.py <standalone.html>`
  3. **Run real browser smoke verification (layered degradation, never fake a pass):**
     `python3 scripts/verify-prototype-runtime.py <standalone.html> --require-text "<key title>"`
     - Exit `0` (`runtime_status=verified`): real Chromium load succeeded with 0 console/page errors and 0 external requests. Optionally pass `--click "<selector>"` and `--screenshot <path.png>` to capture real evidence.
     - Exit `1` (`runtime_status=failed`): fix the prototype and re-run before moving to Stage 8.
     - Exit `3` (`runtime_status=unverified_missing_runtime`): Playwright/Chromium is missing in this environment. If your agent runtime has a built-in browser tool, run the smoke check there; otherwise **explicitly report** `runtime_status=unverified_missing_runtime` and surface the `install_hint` in `acceptance-report.md`—never claim runtime verification passed.
- **Prototype Images (`images`):** Export verified images for every agreed page and state and map each file to its `PAGE-*` and `STATE-*`.

Never claim offline or runtime verification without running the check against the actual packaged artifact.
