# UI spec: density clustering study site

## Audience and job
A visualization researcher (Dominik Moritz's group, or a reviewer of this package) who knows embedding projections and wants to know in under a minute whether the "similar quality" sentence in arXiv 2504.07285v2 holds up when measured. The job: read the question and the paper's result, see our measured result with its interval and margin, then open one projection seed, check its numbers, compare it with another seed and export what they looked at.

## Visual direction
The research object is a density map: a 2D projection binned onto a 1000 x 1000 grid, smoothed, and cut into clusters along density contours. The site borrows from a survey map sheet, not from a dashboard. Paper-toned ground, thin ruled lines like a map's graticule, one teal used the way a map uses its water colour: only for the thing being measured. The single chart is an equivalence corridor, drawn like a contour band: the 0.05 margin is a pale band, zero is a hairline, each seed is a dot and the 95% interval is a bar.

## Type pairing
Optima (fallback: Candara, system sans) for headings and labels at weights 400 and 500; Georgia for running text; ui-monospace with tabular figures for every number. No uppercase tracked labels.

## Palette with contrast
Declared in palette.json and checked by `prt contrast`.
- Light: ground #f6f4ee, text #1d2326 (14.46:1), muted text #4f5a5e (6.46:1), accent #246c78 (5.47:1 on ground), rule #7a8583 as a UI line.
- Dark: ground #121819, text #e6ebe8, muted #a9b6b4, accent #7cc3cf, rule #6b7a79 (4.0:1).

## Spacing
4 px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Sections 48 px apart, groups 16 px, items 8 px.

## Layout archetype
Survey sheet: a split first screen with question, the paper's result and our finding on the left and the equivalence corridor on the right; then the paper half beside our half under setting-named headings; then a full-width projection bench (seed list, evidence sheet, truncation switch, compare picker, export); then closed disclosures for methods and limits, evidence, sources and licenses. At narrow widths and 200% text every split stacks into one column.

## Signature visualisation
Equivalence corridor: the 0.05 margin band, a zero hairline, 5 seed dots per truncation row and the 95% interval bar, with the selected seed ringed in the accent. Numbers live beside it in text, not inside the SVG.

## Control states
Buttons and the seed list: rest (hairline border), hover (ground step), focus (3 px outline in text colour), pressed or selected (`aria-pressed`, accent left rule and bold label), disabled not used. Select menus use the native control.

## Motion
One user-started walk through the 5 seeds (Play, 5 steps, 900 ms each), pausable, stops on a hidden tab, replaced by a static view under reduced motion (the Play button is hidden).

## Copy tone
Plain and specific. Every number carries its denominator and its setting. The heading over a result names the split and truncation it comes from.

## References used
1. USGS topographic map sheets: paper ground, hairline graticule and one water colour; informed the palette and rules.
2. The embedding-atlas viewer's own density contours: informed the corridor drawn as a band rather than bars.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): informed the audit pass (no gradients, no tracked uppercase, one accent, one chart).
4. Equivalence-test plots in clinical reporting (TOST with a margin band): informed the corridor geometry.
