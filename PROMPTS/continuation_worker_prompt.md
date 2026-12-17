# Continuation worker prompt (remaining 46 units, 17 December 2026)

Executed by 5 parallel Antigravity subagents (`Gemini 4 Neon (Google) at extra high effort`, session `main`, 17 December 2026)
over disjoint slices:
- Translator A: `P40-07`–`P40-10`, `P41-01`–`P41-03`, `P42-01`–`P42-03` (10 units)
- Translator B: `P43-01`–`P43-10` (10 units)
- Translator C: `P44-01`–`P44-11` (11 units)
- Translator D: `P44-12`–`P44-21` (10 units)
- Translator E: `P44-22`, `P45-01`–`P45-03`, `BK-01` (5 units)

## Prompt template

Translate the assigned German units (`units/<uid>.de.tex`) of Emmy Noether's collected works into academic Vietnamese (`out/vi/<uid>.vi.tex`) and verify every unit by script (`verify_vi.py`).

1. **Startup:** Read `GLOSSARY_vi.tsv` in full and enforce its Vietnamese mathematical terminology consistently across every occurrence. Read `out/vi/P40-06.vi.tex` for formatting and style continuity.
2. **Whole and faithful:** Translate every sentence, heading, footnote, table cell, and display fresh from `<uid>.de.tex`, in its exact place. Nothing summarized, omitted, moved, or added. No parenthetical German glosses or translator comments.
3. **Exact 1-to-1 line correspondence:** Line N of `<uid>.vi.tex` maps to line N of `<uid>.de.tex` (exact same total line count; empty lines stay empty; formula-only and structural LaTeX lines stay verbatim). Keep every LaTeX command, environment, `\label`, `\ref`, `\eqref`, `\cite`, `\footnote`, `\srcfn`, `\srcfnmark`, `\srcfntext`, `\NoetherSrcNote`, `\srcspaced`, `\srcspacedit`, footnote marker (`1)`, `*)`), and brace balance intact. No preamble, no Markdown, no code fences.
4. **Math identical in exact order:** Every math segment (`$...$`, `\(...\)`, `\[...\]`, `$$...$$`, math environments, `\srcdisplay*` formula arguments) stays token-for-token identical to the German in exact order. Translate ONLY prose words inside `\text{...}`, `\mbox{...}`, `\textrm{...}`, `\hbox{...}`, `\textit{...}`, `\textup{...}`, `\textnormal{...}` (and prose of footnotes inside displays). Never substitute Unicode math symbols outside math.
5. **No German left:** Translate all German words and abbreviations (`d. h.` -> `tức là`, `z. B.` -> `ví dụ`, `usw.`/`u. s. w.` -> `v.v.`, `bzw.`/`resp.` -> `tương ứng`/`hoặc`, `vgl.`/`Vgl.` -> `xem`/`Xem`, `S.` -> `tr.`, `Bd.` -> `Tập`, `Teil` -> `Phần`), EXCEPT original titles of cited works and proper names/journals/cities. Replace German quotes (`\glqq{}`/`\grqq{}`, `„...“`, `«...»`) with LaTeX quotes `` ``...'' ``.
6. **Verification loop:** Run `verify_vi.py <uid>` on every unit until `passed: true` (`math_equal == "equal"`, `structure_ok` starting with `ok`, `german_left_count == 0`, `unicode_math_count == 0`). If `outlier: true`, perform a full line-by-line re-read against `units/<uid>.de.tex`, fix any omission or addition, and re-verify. Record all failed-then-fixed attempts for `CHECK_EVENTS.tsv`.
