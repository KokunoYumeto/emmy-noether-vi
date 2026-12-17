# Mechanical translation specification (Job 8, 17 December 2026)

Excerpted from the task specification written by Claude Opus 5.5 (Anthropic) at effort max (`GEMINI_in_109.md`, 17 December 2026) and executed for Vietnamese (`vi`) on `Gemini 4 Neon (Google) at extra high effort`.

## The material

Everything is in `C:\Users\Floris\Documents_bulk\noether_id_tr_vi_20261217\`.
- `units/<uid>.de.tex`: the German, cut at paragraph ends into 257 units (`P01-01` to `P45-..`, then `BK-01`), 2,148,596 characters in all. The text is the German release noether-de-2026-10-26 with its misprints corrected (`05-noether-de-emendations.tex`). `units.json` gives each unit's work, paper and lines.
- 199 of the units belong to the works in the Hexagon deposit: Papers 1-43 except 17, 32, 34 and 38, and the back matter (the bibliography and the lists). The other 58 belong to the six works that are on GitHub only: Papers 17, 32, 34 and 38, the lectures of 1929/30 (`P44`), and Kapferer's paper with its supplement (`P45`). Every unit is part of the job, because the GitHub editions carry every work.
- The earlier trials are not used as text. They are Indonesian Paper 36 and the opening of Paper 6, Turkish Paper 36, and Vietnamese Paper 1, in `C:\Users\Floris\Documents\noether_hub_20261025\r8\partial_build\{id,tr,vi}-current\`. Read them for terms if they help; the new editions are translated from the German throughout.
- How a finished translation of ours keeps the German's LaTeX: the English edition, `C:\Users\Floris\Documents\noether_hub_20261025\r12\releases\en\05-noether-en-emendations.tex`.

## The task

For each of Indonesian (`id`), Turkish (`tr`) and Vietnamese (`vi`), every unit is translated from the German and written to `out/<lang>/<uid>.<lang>.tex`. Each unit is checked and gets its row in `PROGRESS_<lang>.tsv`. The job is done when all 257 units of all three languages are translated and pass every check below.

1. **Whole and faithful.** Every sentence, heading, footnote, table and display of the unit is translated, in its place. Nothing is summarized, shortened, merged, moved or left out, and nothing is added. A remark of yours goes into `OPEN_DECISIONS.md`, never into the text.
2. **The formulas are the German's.** Every math-mode segment is the German's, character for character, in the same order. Only words inside `\text{...}`, `\mbox{...}` and the like are translated. Letter styles (`\mathfrak`, script, bold) stay as in the German.
3. **The LaTeX is kept.** Every command of the German that is not text stays as it is:
   - environments, `\label`, `\ref`, `\cite`;
   - `\footnote` and every footnote counter command;
   - spacing, and the line structure of displays.
   The file holds the translation and nothing else: no preamble, no comments of your own, and no Markdown.
4. **No German is left,** except the titles of German works cited, which stay in German as in our other editions, and proper names.
5. **One term, one word.** Before translating, build `GLOSSARY_<lang>.tsv` with three columns: the German term, the term used, and its source or reason.
   - Use the established term of that language's university mathematics where there is one. Otherwise choose a term, record it, and keep to it.
   - Every occurrence gets the glossary's word. A term changed later is changed in every unit already written.
6. **The language's own conventions** for punctuation, quotation marks and numbers in running text. Formulas are unchanged.

**Mathematics stays in LaTeX.** Every formula, symbol and variable of mathematics is written in LaTeX math mode (`\(...\)` inline, `\[...\]` displayed), in statements, proofs, notes, tables and rows alike. Never replace LaTeX by Unicode symbols or plain-text stand-ins (such as ⊗, ≤, ∈, R^n, x_1 or D′(U) written as text): a reader's renderer typesets LaTeX, while mathematics in plain text cannot be typeset, searched or reused, and a published page shows it broken. Where the material you work from has its mathematics in LaTeX, keep that LaTeX and change only what your correction changes; where you write new text, write its mathematics in LaTeX from the start. A statement, proof or row whose mathematics is not in LaTeX is not finished: check every one you write before you count it as done.

**Every citation has its entry.** Everything you write or keep that cites human work (a paper, a volume, a unit, a row, a note) carries its bibliography with it. Every `\cite` key, and every work the text names, has an entry: the authors, the title, the journal with its volume, year and pages, or the publisher, place, year and edition of a book, and the DOI, the arXiv identifier or the authors' own open copy; its data checked at a source of record (the publisher's page, the DOI's record, zbMATH, MathSciNet, arXiv). An entry holds the work's bibliographic data and nothing else: what you checked, where and how goes into your check records, never into the entry, so no reading notes, verification remarks, file names, paths, model names or dates of your work in an entry; and never the address of an upload of a book or paper still in copyright. A citation without its entry, a bare key, or an entry left for later is not finished, and nothing that has one is delivered as ready. Where a unit or a row is taken out of a paper, the entries it cites go with it. Where a cited work does not exist as cited, or does not state what the text uses it for, the citation is replaced by the human work that does, at its exact locator; where no work does, the passage says that it cites no source, and the finding is recorded.
In this job the citations and the entries are the German's: those in the papers' footnotes and reference lists, and the bibliography and lists of the back matter (`BK-01`). The translation carries every one of them in its place, with its bibliographic data as the German gives it, and adds none and drops none. Record in `OPEN_DECISIONS.md`, with its unit:
- a citation of the German without its entry;
- an entry whose data you find wrong.
These go to the editions' own bibliography check. The translated text keeps the German's form.

## The check, for every unit, before it counts as done

Compare the unit with the German by script, and record the results in its row of `PROGRESS_<lang>.tsv`:
- the math segments of the translation, in order, against the German's (the words inside `\text` aside): equal, or not;
- the number of `\footnote` commands and of environments against the German's, and every brace and environment balanced;
- German words left outside math, apart from the titles and names of item 4: their count;
- mathematics written as Unicode characters: its count;
- the length against the German, as a ratio, beside the language's ratio over all units done so far.
A unit whose ratio stands far from the language's ratio is read again against the German, and redone where it lacks or adds text. A unit that fails a check is redone; it is never reported as done.

The `state` column takes exactly one of `checked` and `redoing`. A value outside these two is not a state.

**Check events.** `PROGRESS_<lang>.tsv` holds each unit's current state. `CHECK_EVENTS.tsv` is a log of every check made, one row per check, never replaced, so that a unit that was redone shows both the failed check and the passing one.
- Each row gives: statement id, date, who (model, effort, run), type, outcome.
- The statement id is the unit's language and id, for example `id.P01-01`.
- The who is "Gemini 4 Neon (Google) at extra high effort", with the session's name and "Job 8".
- The type is one of the standard list: targeted proof check / independent re-proof / computation or formal certificate / used and rechecked in this run / carried as background without fault found / refuted, with the refined statement's id.
  - In this job, the script comparison of a unit with the German is a computation or formal certificate.
  - A unit read again against the German because its ratio stood far off is used and rechecked in this run.
  - The other types do not occur here.
- The outcome is `passed`, or `failed:` with the checks it failed.

## Records, and only these

`out/<lang>/`, `GLOSSARY_<lang>.tsv`, `PROGRESS_<lang>.tsv` (uid, state, the five check results, the date), `CHECK_EVENTS.tsv` and `OPEN_DECISIONS.md`. Keep no copies of units, no files from before and after a change, and no receipts.

**No copies of sources in any ZIP you return.** No ZIP you return holds an unchanged copy of an attached file, or a
copy or plain text extraction of another author's paper, book or scan. We have the attached files; for a source you
fetched yourself, record the citation, the address, the SHA-256 and the pages used. Whatever this task asks you to
deliver (transcriptions, translations, editions, notes, programs, figures) always goes in.

## Order

**One edition at a time.** The editions are finished one at a time, in the order this prompt gives: the edition being finished goes through every step to its release (every file, every check, every page looked at with its record) before the next edition is opened. Nothing of the next editions runs beside it: no whole-file readings, candidates, reviews, installs or builds of another edition until the current one is released. Within the edition being finished, use the cores and the memory as the work needs (its builds, readers and page views in parallel). Work already done for a later edition stays as it is, with its records, and is taken up when that edition's turn comes; nothing is discarded or redone. Here "edition" means a language: in a session that has more than one, Indonesian first, then Turkish, then Vietnamese. Within a language, translate the units in the order of `units.json`.

## Credit

Every record names the work as done by Gemini 4 Neon (Google) at extra high effort, with the session's name from your ledger. Use that string and no other.

**No shortcuts.** Do the task as it is written, in full, for every item. None of the following is a way of doing it, and each of them leaves the item undone: mathematics written as plain text or Unicode symbols in place of LaTeX; a summary, an outline or a sample in place of the full text; an image, screenshot or scan of a page in place of its transcription; a placeholder ("=", "unchanged", "see above") in place of the text it stands for; one reason or one note repeated across many rows; a source's wording copied; a result filed in a lower class because finding its source took longer; an item marked open, conditional or incomplete because finishing it took longer; a stop, or a statement that the work is finished or not authorized, while items remain. Every requirement of this prompt holds for every item. Before you count an item as done, check it against each requirement and record that check; an item that fails a check is redone, and is not reported as done.

**Never stop to ask: decide it yourself, record it, continue.** No one reads this chat while you work, and no answer will come. Do not stop to ask questions, to propose exceptions or to wait. Where these instructions do not settle a case, or two of them seem to conflict, or a case falls outside a rule that limits what you may use or change, decide it yourself by the purpose of the task stated at the top: record the case, the options, your decision and its reason in `OPEN_DECISIONS.md`, apply the same decision to every case of the same kind, and go on. A checkpoint is not a stopping point: after each checkpoint, go on with the work where you left it. The task ends only when the outcome stated in this prompt is met.
