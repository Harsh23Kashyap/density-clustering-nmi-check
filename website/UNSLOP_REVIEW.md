# Unslop review

Audit list: references/signs.md from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens reviewed as images: qa/screenshots/desktop-home.png and qa/screenshots/phone-text-250.png (2 of the 3 allowed). The phone image at 250% text is 26,416 px tall, so it was read with a DOM probe as well (1 h1, scroll width 390 px at a 390 px viewport).

## Signs checked

- Surfaces and color: no gradients, glows, blobs or glass. One teal accent, used for the selected seed ring, the selected control rule, links and the export button. Pass.
- Type: headings at weight 400 and 500, no uppercase tracked labels, no italics for emphasis, numbers in ui-monospace with tabular figures. Pass.
- Icons: none, no emoji. Pass.
- Spacing: 4 px steps; sibling sections share one rule and one gap. Pass after fix 2 below.
- Copy: no greeting, no exclamation marks, no hype words; labels carry no trailing periods. Pass.
- Components: one chart with one neutral series and one highlight; no pills, no badges, no stat cards with sparklines. Pass.
- Landing and hero: split first screen, one link action, no centered stack. Pass.
- Motion: one user-started walk through 5 seeds, hidden under reduced motion; press uses a small scale down only. Pass.

## Found and fixed

1. Body text hyphenated mid-word ("differ-ence", "ex-port", "check_ex-port.py") because the base stylesheet sets `hyphens: auto`. Set `hyphens: manual` for running text.
2. The masthead rule stopped at about half the content width because the label inherited the 68ch paragraph limit. Removed the limit for that label.
3. Chart row labels at 13 px read small next to the dots. Raised to 14 px.
4. Earlier QA run: at 200% and 250% text the bench rail and evidence list squeezed into narrow columns and the export button overflowed a 390 px phone. Replaced the fixed two-column grids with wrapping layouts, put the evidence list in one column, let buttons wrap, and moved page padding to px.
5. Earlier QA run: desktop Lighthouse CLS of 0.80 from the footer jumping when the app appeared. The main area now reserves the viewport height and the status line keeps its space.

## Result
After these fixes the final QA run is recorded in qa/qa-report.json.
