# Unslop review

Method: the Unslop signs list and checklist (Damir Sokolovsky, CC BY 4.0, commit 620163e), applied to the QA screenshots. Screenshots opened as images: 3 in total (desktop home and phone at 250% text from the first QA run, tablet at 200% text from the second run). The phone 250% capture from the first run was 28,355 px tall and too small to read at display scale, so its layout was judged from measured section heights instead.

## Direction

- Product: a study page that puts the Baleen paper's result beside our FIFO against LRU test, with a bay where each trace can be read, compared and exported.
- Character: exact, dim, mechanical.
- World: a storage rack at night, drive trays with printed labels and one status LED each.
- Moments: the saved trace's tray label on the first screen and the peak-load chart.
- Signature: the tray LED, lit amber where d reached the 1.0-point target, hollow where it sat below the floor.

## Signs found in the first QA run, and the fix

1. Evidence labels drawn as bordered chips after every paragraph (components: pills for meta). Now quiet muted mono text with no border.
2. Chart value text wrapped mid-phrase, with "d" at the end of one line and its value on the next (spacing and alignment). The value column is gone: d sits beside the trace name in one aligned column, and both peak loads are the row's accessible label and appear in the evidence sheet.
3. Evidence file paths floating as a third column beside the tray label in the sheet (layout). Moved out of the sheet; the files are listed in the Evidence disclosure.
4. The paper's reported result appeared on the first screen and again in the paper half (copy: a paragraph that repeats the one before it). The paper half now carries the aim, the method and our replay; the reported result stays on the first screen under its own setting heading.
5. The status line "Saved results loaded" stayed on screen after loading (chrome noise; QA also flagged its 1 px visually hidden box as squeezed text). It is now hidden once the data loads and shown again on Retry.
6. A heading, "Secondary measures on the same evaluation traces", did not name its setting. Secondary measures, run checks and the development slice now sit in disclosures under the heading of the test they belong to, each summary naming its own setting.
7. Phone at 250% text was 28,355 px tall, past the height a single full-page capture renders, so the capture repeated the top of the page. Long result paragraphs moved into setting-named disclosures, the lede and kickers were shortened and the header meta line is hidden on phones, where the footer repeats it.

## Checked and not found

No gradients, glows, coloured shadows, blobs or glass; no emoji; no uppercase tracked labels; no exclamation marks, greeting headline or hype words; weights 400 and 500 only; one accent (#ffd147) used for FIFO marks, lit LEDs, the primary action and the one figure that matters; one chart; one primary action on the first screen; no looping or entrance motion; numbers in tabular mono with one format per measure.

## Template check

Swapping the product name for another product's leaves the tray labels, the trace names, the RejectX and LRU copy and the LED legend in place, none of which fit another study, so the screen belongs to this one.

## QA runs

- Run 1: 38 of 40 checks passed. The two failures were the visually hidden status line counted as text squeezed into a narrow column at 200% and 250% text. The site gate also flagged two license version numbers, now in claims-allow.txt.
- Run 2, after the fixes above: 40 of 40 passed. Phone at 250% text measured 15,435 px tall, under the single-capture limit.
- Run 3, after one heading was renamed to name its setting ("Saved trace from our FIFO against LRU test, largest d"): 40 of 40 passed; phone at 250% text 15,531 px, tablet at 200% text 6,520 px. Reports 1 and 2 are in qa/history.

## Not verified

The phone 250% capture was not read by eye: at 15,531 px tall it shows about 50 px wide at display scale. Its overflow and narrow-column checks passed in runs 2 and 3, and the tablet 200% capture, which uses the same stacked layout, read cleanly.
