# UI spec: flash cache eviction study

Written before the markup. Every number on the page comes from claims.json through public/data.json.

## Audience and job

Readers are storage and caching researchers, starting with Nathan Beckmann's group. The page has one job: show what the Baleen paper (USENIX FAST 2024) set out to do and found, then show our test of one choice the paper holds fixed, LRU eviction, against FIFO, with the evidence for each of the 6 evaluation traces. A visitor should leave knowing the verdict (inconclusive, 3 of 6 traces at target), why it is inconclusive, and where each number comes from.

## Direction

- Product: a study page that puts the paper's result and our eviction test side by side, with a bay where each trace can be read, compared and exported.
- Character: exact, dim, mechanical.
- World: a storage rack at night. Hot-swap drive trays with printed labels and one status LED each, brushed aluminium, the disks behind the flash cache.
- Moment: the peak-load chart, one row per trace with the LRU control and FIFO on one track, and the tray label of the saved trace on the first screen.
- Signature: the tray LED. Each evaluation trace is a drive-tray label with one LED: lit amber where FIFO raised peak load past the 1.0-point target, hollow where d sat below the precision floor. It appears on the tray labels, the tray list and the chart rows, and nowhere else.

## Type pairing

System stacks, no font downloads.

- Helvetica Neue for headings and text (`"Helvetica Neue", Helvetica, Arial, sans-serif`). Industrial label lettering suits the tray world.
- Monaco for tray labels, trace names and every figure (`Monaco, Menlo, monospace`), with `tabular-nums`.
- Sizes on a 1.25 scale from 16px: 13, 14, 16, 20, 25, 32, 40. Weights 400 and 500 only. Sentence case everywhere, no tracked uppercase labels, no italic.

## Palette with contrast

One graphite ramp with a faint cool tint, the aluminium of the trays. One accent, drive-bay amber `#ffd147`, kept for the FIFO marks, lit LEDs, the primary action and the one figure that matters. Contrast measured with `prt contrast` on palette.json (dark scheme only; the site has one scheme).

| Role | Foreground | Background | Ratio |
|---|---|---|---|
| Primary text | #e9e7e2 | #17191c page | 14.25 |
| Secondary text | #b9bbbf | #1f2226 tray | 8.31 |
| Muted text | #9a9ea5 | #272b30 label plate | 5.30 |
| Amber figure | #ffd147 | #1f2226 tray | 11.00 |
| Ink on amber button | #17191c | #ffd147 | 12.13 |
| LRU ring (line) | #9aa0a6 | #1f2226 tray | 6.05 |
| Axis line | #6b7078 | #1f2226 tray | 3.20 |

Hairline borders are the primary text colour at 10% opacity. No gradients, glows or coloured shadows.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Page edges 24 (phone) and 32 (wider). Tray padding 20, label plate padding 16, rows in the tray list 48 tall with 4 between them. Space inside a group is smaller than space between groups: 8 under a heading, 48 between sections.

## Layout archetype

Drive-bay split.

1. First screen: the question, the paper's result and our finding with its denominator and control on the left; the saved trace's tray label (Region6, the largest d) on the right; one action, "Open the trace bay".
2. The paper half beside our half, each claim under a heading that names its own setting (paper at LRU with Meta's constants, our Region1 replay with the public constants, our FIFO test on 6 traces).
3. The trace bay: tray list, evidence sheet, compare picker, step-through and export, then the one measured chart.
4. Closed disclosures: application, extension method, reproduction, limits, evidence, sources and licenses.

On phones and at 200% and 250% text every split stacks in reading order.

## Signature visualisation

The peak-load chart draws each trace as one tray row: a hollow neutral ring for the LRU control and a filled amber dot for FIFO on a shared 0 to 80 track (percent of the no-cache peak), joined by a neutral bar. The row's LED states the verdict for that trace. Values sit beside the track as text, so the chart reads without the drawing. Axis ticks are the only structural numbers and are listed in claims-allow.txt.

## Control states

- Tray buttons: idle on the tray surface; hover one surface step up; focus a 3px amber ring; selected a raised plate with a hairline highlight and `aria-pressed="true"`.
- Compare select: native select at 44px, focus ring as above, an empty option for no comparison.
- Export: secondary button, hairline border, 44px.
- Play: secondary button that reads Play, Pause or Play again; its state text sits in a live region. Hidden under reduced motion.
- Loading: status line with `aria-busy`; error: plain sentence and a Retry button.

## Motion

Playback steps through the 6 traces once, 1.4 s per step, started by the visitor, pausable, paused when the tab is hidden, and replaced by the static chart under reduced motion. Hover and selection change colour and background over 150 ms with one ease-out curve. No entrance animation, no looping motion.

## Copy tone

Plain and specific. Every result has its denominator and its evidence label (clean rerun, released-output replay, actual local execution, separately implemented local validation, unrun). No exclamation marks, no hype, no trailing periods on labels and buttons.

## References used

1. Unslop skill and its signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e): one accent used rarely, quiet chrome, one main chart, status dots for categories, the template check. Informed the single amber accent and the LED as the only coloured detail.
2. /ui skill (owner's local design skill): spacing and type scale, the banned palette list and the five default looks. Informed the 4px steps, the 1.25 scale and the choice of a graphite ramp over pure black.
3. Baleen paper, Figure 9 (per-trace peak Disk-head Time) and page 6 (LRU held fixed): informed one row per trace under the paper's own trace names and the LRU control drawn beside FIFO on every row.
4. Package standard, website section (toolkit template): informed the first-screen contents, the disclosures, the export with provenance and the footer lines.
