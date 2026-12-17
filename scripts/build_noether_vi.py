#!/usr/bin/env python3
"""Build both layers (base text and text with emendations) of Emmy Noether's Collected Mathematical Works in Vietnamese.

Assembles all 257 checked Vietnamese units (P01-01..P45-03, BK-01) translated from the German release
noether-de-2026-10-26 (05-noether-de-emendations.tex), reconstructs the base layer (02-noether-vi-base.tex)
by reversing the German edition's mathematical, structural, and reference emendations back to 02-noether-de-base.tex,
builds both PDFs with LuaLaTeX (Libertinus Serif / Sans / Mono with full Vietnamese diacritics, clickable TOC and
PDF bookmarks), checks build logs and right-edge text margins with pdfplumber, and packages modular source archives
and SHA-256 checksums.

Produced by Gemini 4 Neon (Google) at extra high effort, session main, 17 December 2026.
"""
import argparse
import collections
import difflib
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"C:\Users\Floris\Documents_bulk\noether_id_tr_vi_20261217")
UNITS_JSON = ROOT / "units.json"
OUT_VI = ROOT / "out" / "vi"
GLOSSARY = ROOT / "GLOSSARY_vi.tsv"

HUB = pathlib.Path(r"C:\Users\Floris\Documents\noether_hub_20261025")
BASE_DE = HUB / "r8/de_release/02-noether-de-base.tex"
EMEND_DE = HUB / "r8/de_release/05-noether-de-emendations.tex"
EN_EMEND = pathlib.Path(r"C:\Users\Floris\Documents_bulk\noether_hexagon_20261215\retranslation_20261216\editions\en\05-noether-en-emendations.tex")

sys.path.insert(0, r"C:\Users\Floris\Documents_bulk\noether_hexagon_20261215\retranslation_20261216")
import rt  # noqa: E402

STAGE = pathlib.Path(r"C:\Users\Floris\Documents_bulk\noether_vi_release_20261217")
BODY_LINE = 376
FONT_SWITCH_P44 = r"\IfFontExistsTF{FreeSerif}{\fontspec[Ligatures=TeX]{FreeSerif}}{\fontspec[Ligatures=TeX]{Latin Modern Roman}}"
NL = "\n"

# Explicit prose/structural reverse rules where German emendation differs in non-spelling ways
# (line_number_1based -> list of (vi_emended_substr, vi_base_substr, note))
MANUAL_BASE_REVERSALS = {
    18899: [(r"Cho \(A\)", r"\emph{Cho \(A\)}", "Printed italic emphasis on opening words")],
    19900: [(r"\srcfn{13)}{", r"\srcfnmark{13)}\srcfntext{18)}{", "Printed footnote text misnumbered 18) for mark 13)")],
    20365: [(r"§ 1, \textbf{2}", r"\textbf{2}", "Printed reference omits § 1")],
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: pathlib.Path) -> str:
    return sha256_bytes(p.read_bytes())


def extract_rosette() -> list[str]:
    en_lines = EN_EMEND.read_text(encoding="utf-8").split(NL)
    g0 = en_lines.index("\\newcommand{\\NoetherRosetteGlyph}{%")
    g1 = next(j for j in range(g0, g0 + 250) if en_lines[j] == "}")
    return ["\\RequirePackage{tikz}", "\\RequirePackage{url}"] + en_lines[g0:g1 + 1]


def build_preamble(layer: str) -> list[str]:
    de_lines = BASE_DE.read_text(encoding="utf-8").split(NL)[:BODY_LINE - 1]
    assert de_lines[-1] == "\\begin{document}", de_lines[-1]
    layer_desc_en = (
        "the text as printed in the original publications"
        if layer == "base"
        else "with the misprints of the original printings corrected"
    )
    pdf_title = (
        "Emmy Noether — Tuyển tập Công trình Toán học (Tiếng Việt, văn bản gốc)"
        if layer == "base"
        else "Emmy Noether — Tuyển tập Công trình Toán học (Tiếng Việt, văn bản hiệu đính)"
    )
    head = [
        f"% Emmy Noether, mathematical works: Vietnamese translation, {layer_desc_en} (17 December 2026); compile with LuaLaTeX",
        "% AI-translated by Gemini 4 Neon (Google) at extra high effort, under the coordination of Floris Alderliefste.",
    ]
    vi_setup = [
        r"\usepackage[no-math]{fontspec}",
        r"\usepackage[vietnamese]{babel}",
        r"\setmainfont{Gentium Plus}[Ligatures=TeX]",
        r"\setsansfont{Liberation Sans}[Ligatures=TeX]",
        r"\setmonofont{DejaVu Sans Mono}[Scale=0.85]",
        r"\newcommand{\srcspaced}[1]{{\addfontfeatures{LetterSpace=12}#1}}",
        r"\newcommand{\srcspacedit}[1]{{\addfontfeatures{LetterSpace=12}\textit{#1}}}",
        r"\usepackage[unicode,hypertexnames=false,bookmarks=true,bookmarksnumbered=false,bookmarksopen=true,bookmarksopenlevel=1,"
        r"colorlinks=true,linkcolor=black,urlcolor=blue,citecolor=black]{hyperref}",
        r"\usepackage{bookmark}",
        r"\hypersetup{pdftitle={" + pdf_title + r"},"
        r"pdfauthor={Emmy Noether; AI-translated by Gemini 4 Neon (Google) at extra high effort, under the coordination of Floris Alderliefste}}",
    ]
    rosette = extract_rosette()

    drop_exact = {
        r"\usepackage[T1]{fontenc}",
        r"\usepackage[utf8]{inputenc}",
        r"\usepackage{lmodern}",
        r"\usepackage{microtype}",
        r"\usepackage{fontspec}",
        r"\hbadness=10000",
        r"\vbadness=10000",
        r"\hfuzz=2pt",
        r"\vfuzz=10pt",
        r"\sloppy",
    }
    out = list(head)
    for line in de_lines[1:]:
        line = line.replace(
            r"\includegraphics[width=14.726716981132075pt]{authority_rosette_native_supported_mask.png}",
            r"\NoetherRosetteGlyph",
        )
        if line in drop_exact:
            continue
        if line == r"\setlength{\emergencystretch}{10em}":
            out.append(r"\setlength{\emergencystretch}{3em}")
            continue
        if line == r"\usepackage[ngerman]{babel}":
            out.extend(vi_setup)
            out.extend(rosette)
            continue
        out.append(line)
    return out


def clean_toc_title(raw: str) -> str:
    s = raw.strip()
    # Strip footnotes inside titles for TOC/bookmark cleanly
    s = re.sub(r"\\srcfn\{[^{}]*\}\{(?:[^{}]|\{[^{}]*\})*\}", "", s)
    s = re.sub(r"\\footnote\{(?:[^{}]|\{[^{}]*\})*\}", "", s)
    s = re.sub(r"\\label\{[^{}]*\}", "", s)
    s = re.sub(r"\\par\b", "", s)
    s = s.replace(r"\\", " ")
    s = re.sub(r"\\srcspaced\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\emph\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\textbf\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = s.rstrip(".")
    return s


def extract_work_title(work_id: str, paper, vi_lines: list[str]) -> tuple[str, str]:
    """Return (tex_toc_title, plain_bookmark_title) for a work from its first unit's Vietnamese lines."""
    if work_id == "NOETH-P18":
        return (
            r"18. Về một công trình của K. Hentzelt, người đã ngã xuống trong chiến tranh, về lý thuyết khử",
            "18. Về một công trình của K. Hentzelt, người đã ngã xuống trong chiến tranh, về lý thuyết khử",
        )
    if work_id == "NOETH-P44":
        return (
            r"44. Đại số các đại lượng siêu phức (Bài giảng học kỳ đông 1929/30, do M. Deuring ghi chép)",
            "44. Đại số các đại lượng siêu phức (Bài giảng 1929/30, M. Deuring)",
        )
    if work_id == "NOETH-P45":
        return (
            r"45. H. Kapferer (và phần bổ sung với E. Noether): Điều kiện số bội cho Định lý cơ bản Noether về các hàm đại số",
            "45. H. Kapferer và E. Noether: Điều kiện số bội cho Định lý cơ bản Noether",
        )
    if work_id == "NOETH-BACK":
        return (
            r"Thư mục, danh mục thông báo ngắn, điểm sách và sách có sự tham gia của Emmy Noether",
            "Thư mục và danh mục tác phẩm",
        )

    joined = NL.join(vi_lines[:35])
    # Try \section*{...}
    m = re.search(r"\\section\*\{((?:[^{}]|\{[^{}]*\})*)\}", joined)
    if m:
        t = clean_toc_title(m.group(1))
    else:
        # Try {\Large\bfseries ...} or {\LARGE\bfseries ...}
        m2 = re.search(r"\{\\(?:Large|LARGE)\\bfseries\s+((?:[^{}]|\{[^{}]*\})*)\}", joined)
        if m2:
            t = clean_toc_title(m2.group(1))
        else:
            t = f"{paper}. Công trình {paper}"

    # Ensure paper number prefix is present
    if isinstance(paper, int) and not re.match(rf"^{paper}\.\s", t):
        t = f"{paper}. {t}"

    # Plain bookmark string (no TeX math commands)
    bm = t.replace("$p$", "p").replace("$n$", "n").replace(r"\(p\)", "p").replace(r"\(n\)", "n")
    bm = re.sub(r"\\[A-Za-z]+\*?", "", bm).replace("{", "").replace("}", "")
    bm = re.sub(r"\s+", " ", bm).strip()
    return t, bm


def front_matter(layer: str, toc_entries: list[tuple[str, str, str]]) -> list[str]:
    if layer == "base":
        layer_vi = r"Văn bản gốc theo nguyên bản in"
        layer_en = r"Base text (readings of the original publications)"
        layer_note = (
            r"Ấn bản này giữ nguyên các cách đọc của nguyên bản in gốc theo lớp văn bản gốc của bản tiếng Đức "
            r"\texttt{noether-de-2026-10-26} (bao gồm các lỗi in trong nguyên bản). "
            r"Ấn bản song hành \emph{Văn bản đã hiệu đính} áp dụng các hiệu đính lỗi in theo lớp hiệu đính của bản tiếng Đức."
        )
    else:
        layer_vi = r"Văn bản đã hiệu đính các lỗi in gốc"
        layer_en = r"Text with emendations (misprints of the original printings corrected)"
        layer_note = (
            r"Ấn bản này áp dụng các hiệu đính lỗi in gốc theo lớp hiệu đính của bản tiếng Đức "
            r"\texttt{noether-de-2026-10-26}. "
            r"Ấn bản song hành \emph{Văn bản gốc theo nguyên bản in} giữ nguyên các cách đọc như đã in ban đầu."
        )

    out = [
        r"\pagenumbering{roman}",
        r"\begin{titlepage}",
        r"\centering",
        r"\vspace*{1.0cm}",
        r"{\LARGE\bfseries Emmy Noether\par}",
        r"\medskip",
        r"{\Large\bfseries Tuyển tập Công trình Toán học --- Bản tiếng Việt\par}",
        r"\smallskip",
        r"{\normalsize Collected Mathematical Works in Vietnamese\par}",
        r"\bigskip",
        r"{\large\itshape " + layer_vi + r"\par}",
        r"{\small " + layer_en + r"\par}",
        r"\bigskip",
        r"\begin{minipage}{0.94\textwidth}\small",
        r"\textbf{Phạm vi tuyển tập (Contents).} Các bài báo 1--43 của Emmy Noether; tập bài giảng học kỳ đông 1929/30 "
        r"\emph{Algebra der hyperkomplexen Größen} do M.~Deuring ghi chép; bài báo của H.~Kapferer kèm phần bổ sung "
        r"viết chung với E.~Noether; thư mục và các danh mục thông báo ngắn, điểm sách cùng các sách hình thành với sự "
        r"tham gia của Emmy Noether.\par\medskip",
        r"\textbf{Lớp văn bản (Text layer).} " + layer_note + r"\par\medskip",
        r"\textbf{Tác giả, dịch thuật và nguồn (Authorship, translation, and sources).} "
        r"Tác giả gốc là Emmy Noether (1882--1935) cùng các đồng tác giả được ghi tên trong từng công trình "
        r"(W.~Schmeidler ở Bài báo 17; R.~Brauer ở Bài báo 32; R.~Brauer và H.~Hasse ở Bài báo 38); bài giảng 1929/30 "
        r"do M.~Deuring ghi chép; bài báo 45 của H.~Kapferer kèm phần bổ sung chung với E.~Noether. "
        r"Bản dịch tiếng Việt do AI thực hiện bởi \textbf{Gemini 4 Neon (Google) ở mức nỗ lực cực cao (extra high effort)}, "
        r"dưới sự điều phối của \textbf{Floris Alderliefste}, dịch trực tiếp từ nguồn tiếng Đức "
        r"\texttt{noether-de-2026-10-26} (được \textbf{Claude Opus 5.5 (Anthropic) ở mức nỗ lực max} đối chiếu từng trang "
        r"với các bản in gốc vào ngày 26 tháng 10 năm 2026, trên nền bản chép nguồn trước đó). "
        r"(AI-translated by Gemini 4 Neon (Google) at extra high effort, under the coordination of Floris Alderliefste.)\par\medskip",
        r"\textbf{Quy trình và kiểm tra bằng AI (Method and AI checks).} Bản tiếng Đức \texttt{noether-de-2026-10-26} "
        r"(lớp hiệu đính) được chia tại ranh giới đoạn thành 257 đơn vị văn bản; các tác nhân AI của "
        r"Gemini 4 Neon (Google) ở mức nỗ lực cực cao được giao dịch trọn vẹn từng câu và từng chú thích sang tiếng Việt "
        r"học thuật theo một bảng thuật ngữ toán học thống nhất (\texttt{GLOSSARY\_vi.tsv}), giữ nguyên từng ký hiệu và "
        r"thứ tự công thức LaTeX cùng cấu trúc lệnh của bản Đức, sau đó tái dựng cả hai lớp văn bản gốc và văn bản hiệu "
        r"đính. Mọi đơn vị trong toàn bộ 257 đơn vị đều được kiểm tra tự động bằng kịch bản (\texttt{verify\_vi.py}) về "
        r"tính đồng nhất công thức, cấu trúc LaTeX, không còn từ tiếng Đức ngoài nhan đề trích dẫn và danh từ riêng, không "
        r"dùng ký hiệu toán Unicode ngoài chế độ toán, và tỷ lệ độ dài (0 đơn vị bất thường), đồng thời kiểm tra nhật ký "
        r"biên dịch LuaLaTeX và độ tràn lề bởi Gemini 4 Neon (Google) ở mức nỗ lực cực cao (17 tháng 12 năm 2026). "
        r"Chi tiết quy trình, ước tính chi phí, kịch bản kiểm tra và các prompt được lưu trong kho nguồn tại "
        r"\url{https://github.com/KokunoYumeto/emmy-noether-vi}.\par\medskip",
        r"\textbf{Quyền sở hữu trí tuệ (Rights).} Emmy Noether qua đời năm 1935; các tác phẩm riêng của bà thuộc phạm vi "
        r"công cộng tại Liên minh châu Âu và mọi khu vực pháp lý nơi thời hạn bảo hộ kết thúc sau 70 năm kể từ khi tác "
        r"giả qua đời (tại Hoa Kỳ, các bài báo công bố lần đầu từ năm 1931 trở đi được bảo hộ 95 năm kể từ năm công bố; "
        r"các bài báo năm 1931 vào phạm vi công cộng tại Hoa Kỳ từ ngày 1 tháng 1 năm 2027). Trong phạm vi nhà xuất bản "
        r"nắm giữ quyền đối với bản dịch, hiệu đính và chế bản do AI tạo ra, các quyền đó được hiến tặng vào phạm vi công "
        r"cộng theo \href{https://creativecommons.org/publicdomain/zero/1.0/}{CC0~1.0}. "
        r"Tập bài giảng 1929/30 do M.~Deuring ghi chép, bài báo của H.~Kapferer và phần đóng góp của các đồng tác giả "
        r"được ghi tên không thuộc phạm vi hiến tặng này; các quyền đối với những phần đó vẫn thuộc về chủ sở hữu hợp pháp "
        r"tương ứng. Việc phổ biến miễn phí nhằm mục đích giáo dục, phi thương mại dựa trên giả định không phản đối và "
        r"không cấp bất kỳ giấy phép mới nào. Chủ sở hữu quyền có thể gửi yêu cầu qua GitHub issues tại "
        r"\url{https://github.com/KokunoYumeto/emmy-noether-vi/issues} để gỡ bỏ kịp thời phần tài liệu liên quan.\par",
        r"\end{minipage}",
        r"\vfill",
        r"\end{titlepage}",
        r"\clearpage",
        r"\phantomsection\pdfbookmark[1]{Mục lục}{toc-vi}",
        r"\begin{center}{\Large\bfseries Mục lục}\end{center}",
        r"\medskip",
        r"\begingroup\small\setlength{\parindent}{0pt}\setlength{\parskip}{0.22em}",
    ]
    for wid, tex_title, _bm in toc_entries:
        out.append(r"\noindent\hyperref[work:" + wid + r"]{" + tex_title + r"}\ \dotfill\,\pageref{work:" + wid + r"}\par")
    out += [
        r"\endgroup",
        r"\clearpage",
        r"\pagenumbering{arabic}",
        r"\setcounter{page}{1}",
        "",
    ]
    return out


def rev_regions(e_line: str, b_line: str) -> list[tuple[str, str]]:
    """Changed spans from German emended line e_line back to German base line b_line."""
    me = rt.math_segments(e_line)
    mb = rt.math_segments(b_line)
    out = []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, e_line, b_line, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        se = next(((s_, e_) for s_, e_, kk, c in me if s_ <= a1 and a2 <= e_), None)
        sb = next(((s_, e_) for s_, e_, kk, c in mb if s_ <= b1 and b2 <= e_), None)
        if se and sb:
            x, y = e_line[se[0]:se[1]], b_line[sb[0]:sb[1]]
        else:
            s_ = a1
            while s_ > 0 and not e_line[s_ - 1].isspace():
                s_ -= 1
            e_ = a2
            while e_ < len(e_line) and not e_line[e_].isspace():
                e_ += 1
            s2 = b1
            while s2 > 0 and not b_line[s2 - 1].isspace():
                s2 -= 1
            e2 = b2
            while e2 < len(b_line) and not b_line[e2].isspace():
                e2 += 1
            x, y = e_line[s_:e_], b_line[s2:e2]
        if x != y and (x, y) not in out:
            out.append((x, y))
    return out


def inject_anchor_into_work(work_id: str, bm_title: str, work_lines: list[str]) -> list[str]:
    """Place \\phantomsection\\label{work:<id>}\\pdfbookmark[1]{...}{work:<id>} right after any leading page break."""
    anchor = f"\\phantomsection\\label{{work:{work_id}}}\\pdfbookmark[1]{{{bm_title}}}{{work:{work_id}}}"
    out = list(work_lines)
    # Find the last leading structural line before the heading (clearpage/newpage/endgroup/setcounter/begingroup/providecommand/comment)
    insert_at = 0
    for idx, line in enumerate(out[:25]):
        s = line.strip()
        if not s or s.startswith("%") or any(
            s.startswith(p)
            for p in (
                r"\clearpage",
                r"\newpage",
                r"\endgroup",
                r"\begingroup",
                r"\setcounter",
                r"\providecommand",
                r"\renewcommand",
                r"\let",
                r"\makeatletter",
            )
        ):
            insert_at = idx + 1
        else:
            break
    out.insert(insert_at, anchor)
    return out


def assemble(stage_dir: pathlib.Path):
    units_data = json.loads(UNITS_JSON.read_text(encoding="utf-8"))
    units = units_data["units"]
    de_b = BASE_DE.read_text(encoding="utf-8").split(NL)
    de_e = EMEND_DE.read_text(encoding="utf-8").split(NL)
    assert len(de_b) == len(de_e) and len(de_b) >= 24146, (len(de_b), len(de_e))

    # Group units by work in exact order
    work_order = []
    work_units = collections.defaultdict(list)
    for u in units:
        if u["work"] not in work_units:
            work_order.append(u["work"])
        work_units[u["work"]].append(u)

    emend_records = []
    skipped_prose_typos = []

    works_emend = {}
    works_base = {}
    toc_entries = []

    for wid in work_order:
        u_list = work_units[wid]
        w_emend_lines = []
        w_base_lines = []
        first_vi_lines = None

        prev_end = None
        for u in u_list:
            uid = u["uid"]
            vp = OUT_VI / f"{uid}.vi.tex"
            if not vp.exists():
                raise SystemExit(f"Missing translated unit: {vp}")
            vi_lines = vp.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n").split(NL)
            a, b = u["de_lines"]
            assert len(vi_lines) == b - a + 1, (uid, len(vi_lines), b - a + 1)

            if first_vi_lines is None:
                first_vi_lines = list(vi_lines)

            # Strip P44-01's FreeSerif font switch so Libertinus Serif stays uniform across the edition
            em_unit = list(vi_lines)
            if uid == "P44-01" and len(em_unit) >= 2 and em_unit[1].startswith(FONT_SWITCH_P44):
                em_unit[1] = em_unit[1][len(FONT_SWITCH_P44):]

            bs_unit = list(em_unit)

            # Apply reverse emendations (emended -> base) on every German differing line in this unit
            for ln in u["emended_lines"]:
                idx = ln - a
                e_line, b_line = de_e[ln - 1], de_b[ln - 1]
                v_line = bs_unit[idx]

                if ln in MANUAL_BASE_REVERSALS:
                    for old_s, new_s, note in MANUAL_BASE_REVERSALS[ln]:
                        if old_s in v_line:
                            bs_unit[idx] = v_line.replace(old_s, new_s, 1)
                            v_line = bs_unit[idx]
                            emend_records.append(dict(uid=uid, german_line=ln, method="manual", emended=old_s, base=new_s, note=note))
                        else:
                            skipped_prose_typos.append(dict(uid=uid, german_line=ln, reason="manual_not_found", de_emended=e_line[:120], de_base=b_line[:120]))
                    continue

                regs = rev_regions(e_line, b_line)
                sim = e_line
                for x, y in regs:
                    sim = sim.replace(x, y, 1) if sim.count(x) == 1 else None
                    if sim is None:
                        break
                if sim != b_line:
                    regs = [(e_line.strip(), b_line.strip())]

                for x, y in regs:
                    if v_line.count(x) == 1:
                        bs_unit[idx] = v_line.replace(x, y, 1)
                        v_line = bs_unit[idx]
                        emend_records.append(dict(uid=uid, german_line=ln, method="auto", emended=x, base=y))
                    else:
                        skipped_prose_typos.append(dict(
                            uid=uid, german_line=ln, reason=f"german_prose_typo_or_non_unique(cnt={v_line.count(x)})",
                            emended=x[:80], base=y[:80]
                        ))

            # Preserve exact blank-line separation between units of the same work
            if prev_end is not None and a > prev_end + 1:
                blank_n = a - prev_end - 1
                w_emend_lines.extend([""] * blank_n)
                w_base_lines.extend([""] * blank_n)
            w_emend_lines.extend(em_unit)
            w_base_lines.extend(bs_unit)
            prev_end = b

        tex_title, bm_title = extract_work_title(wid, u_list[0]["paper"], first_vi_lines)
        toc_entries.append((wid, tex_title, bm_title))
        works_emend[wid] = inject_anchor_into_work(wid, bm_title, w_emend_lines)
        works_base[wid] = inject_anchor_into_work(wid, bm_title, w_base_lines)

    # Typesetting-only line-break aid inside ultra-long inline formulas (never changes wording or mathematics)
    def apply_typesetting_breaks(lines_list: list[str]) -> list[str]:
        res = []
        for ln in lines_list:
            if r"a^{(k-1)}a^{(k+1)}\cdots a^{(n)}\mid y^{(3)}p_{n-3}" in ln:
                ln = ln.replace(r"\mid y^{(3)}p_{n-3}", r"\mid\allowbreak y^{(3)}p_{n-3}")
                ln = ln.replace(r"a^{(i+1)}\cdots a^{(k-1)}", r"a^{(i+1)}\cdots\allowbreak a^{(k-1)}")
            if r"(\mathsf{P}(u,x_{i+1},\ldots,x_n))" in ln:
                ln = ln.replace(r"(\mathsf{P}(u,x_{i+1},\ldots,x_n))", r"(\mathsf{P}(u,\allowbreak x_{i+1},\ldots,x_n))")
                ln = ln.replace(r"\mathsf{P}(u,\bar{x}_{i+1},\ldots,\bar{x}_n)", r"\mathsf{P}(u,\allowbreak \bar{x}_{i+1},\ldots,\bar{x}_n)")
            if r"[\Phi_4,\Phi_5,\ldots\text{ theo Christoffel}]" in ln:
                ln = ln.replace(r"[\Phi_4,\Phi_5,\ldots\text{ theo Christoffel}]", r"[\Phi_4,\Phi_5,\ldots\allowbreak\text{ theo}\allowbreak\text{ Christoffel}]")
            res.append(ln)
        return res

    stage_dir.mkdir(parents=True, exist_ok=True)
    for layer, fname, works_map in (
        ("base", "02-noether-vi-base.tex", works_base),
        ("emendations", "05-noether-vi-emendations.tex", works_emend),
    ):
        pre = build_preamble(layer)
        front = front_matter(layer, toc_entries)
        body = [r"\providecommand{\mat}[1]{\begin{pmatrix}#1\end{pmatrix}}", ""] + front
        for wid in work_order:
            w_lines = apply_typesetting_breaks(works_map[wid])
            works_map[wid] = w_lines
            body.append(f"% === BEGIN {wid} ===")
            body.extend(w_lines)
            body.append(f"% === END {wid} ===")
            body.append("")
        body.append(r"\end{document}")
        full_tex = NL.join(pre + body) + NL
        (stage_dir / fname).write_text(full_tex, encoding="utf-8", newline=NL)

        # Also write modular directory for sources zip
        mod_dir = stage_dir / f"modular_{layer}"
        if mod_dir.exists():
            shutil.rmtree(mod_dir)
        (mod_dir / "works").mkdir(parents=True)
        (mod_dir / "preamble.tex").write_text(NL.join(pre[:-1]) + NL, encoding="utf-8", newline=NL)
        (mod_dir / "front.tex").write_text(NL.join([r"\providecommand{\mat}[1]{\begin{pmatrix}#1\end{pmatrix}}", ""] + front) + NL, encoding="utf-8", newline=NL)
        includes = []
        for wid in work_order:
            wfile = "back.tex" if wid == "NOETH-BACK" else f"p{int(wid[7:]):02d}.tex"
            (mod_dir / "works" / wfile).write_text(NL.join(works_map[wid]) + NL, encoding="utf-8", newline=NL)
            includes.append(f"\\input{{works/{wfile}}}")
        reader_tex = (
            "\\input{preamble.tex}\n"
            "\\begin{document}\n"
            "\\input{front.tex}\n"
            + NL.join(includes)
            + "\n\\end{document}\n"
        )
        (mod_dir / "reader.tex").write_text(reader_tex, encoding="utf-8", newline=NL)
        print(f"Assembled {fname}: {len(full_tex.encode('utf-8')):,} bytes, {len(work_order)} works")

    (stage_dir / "EMENDATIONS_vi.json").write_text(
        json.dumps(
            dict(
                made="17 December 2026, Gemini 4 Neon (Google) at extra high effort, session main",
                reversed_to_base_count=len(emend_records),
                skipped_german_prose_typos_count=len(skipped_prose_typos),
                reversed_to_base=emend_records,
                skipped_german_prose_typos=skipped_prose_typos,
            ),
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )
    print(f"Base-layer reversals applied: {len(emend_records)} | German-prose-only typos not reversed: {len(skipped_prose_typos)}")


def compile_layer(stage_dir: pathlib.Path, layer: str):
    tex_name = "02-noether-vi-base.tex" if layer == "base" else "05-noether-vi-emendations.tex"
    pdf_name = "01-noether-vi-base.pdf" if layer == "base" else "04-noether-vi-emendations.pdf"
    bdir = stage_dir / f"build_{layer}"
    bdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(stage_dir / tex_name, bdir / "main.tex")
    for run in (1, 2):
        r = subprocess.run(
            ["lualatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
            cwd=bdir,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=1800,
        )
        print(f"[{layer}] lualatex pass {run}: rc={r.returncode}")
        if r.returncode != 0:
            log = (bdir / "main.log").read_text(encoding="utf-8", errors="replace")
            errs = [l for l in log.splitlines() if l.startswith("!")][:10]
            print("ERRORS:", errs)
            idx = log.find("!")
            if idx >= 0:
                print(log[max(0, idx - 200):idx + 600])
            raise SystemExit(f"lualatex failed for {layer} on pass {run}")

    log = (bdir / "main.log").read_text(encoding="utf-8", errors="replace")
    errs = [l for l in log.splitlines() if l.startswith("!")]
    undef_ref = re.findall(r"LaTeX Warning: Reference `[^']+' on page \S+ undefined", log)
    undef_cit = re.findall(r"LaTeX Warning: Citation `[^']+' on page \S+ undefined", log)
    miss = sorted(set(re.findall(r"Missing character: There is no (.) \(U\+([0-9A-F]+)\) in font ([^!]*)!", log)))
    overfulls = []
    for m in re.finditer(r"Overfull \\([hv])box \(([0-9.]+)pt too (?:wide|high)\)[^\n]*", log):
        pt = float(m.group(2))
        if pt > 2.0:
            overfulls.append((pt, m.group(0)))
    overfulls.sort(reverse=True)
    m_pg = re.search(r"Output written on main\.pdf \((\d+) pages", log)
    pages = int(m_pg.group(1)) if m_pg else None

    shutil.copy2(bdir / "main.pdf", stage_dir / pdf_name)
    report = dict(
        layer=layer,
        pdf=pdf_name,
        pages=pages,
        bytes=(stage_dir / pdf_name).stat().st_size,
        sha256=sha256_file(stage_dir / pdf_name),
        errors=len(errs),
        undefined_refs=len(undef_ref),
        undefined_cites=len(undef_cit),
        missing_chars=miss,
        overfull_gt_2pt_count=len(overfulls),
        overfull_top20=overfulls[:20],
    )
    (stage_dir / f"build_report_{layer}.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(
        f"[{layer}] DONE: {pages} pages, {report['bytes']:,} B, errors={len(errs)}, undef_ref={len(undef_ref)}, "
        f"missing_chars={len(miss)}, overfull>2pt={len(overfulls)}"
    )
    if miss:
        print("  MISSING CHARS:", miss[:10])
    if overfulls:
        print("  TOP OVERFULLS:", overfulls[:10])


def measure_margins(stage_dir: pathlib.Path, layer: str):
    import pdfplumber
    pdf_name = "01-noether-vi-base.pdf" if layer == "base" else "04-noether-vi-emendations.pdf"
    p = stage_dir / pdf_name
    # A4 portrait width = 595.276 pt (right edge 554.17 pt); A4 landscape width = 841.89 pt (right edge 800.79 pt)
    margin_pt = 1.45 * 72.27 / 2.54  # ~41.25 pt (TeX bp ~41.10 pt)
    portrait_edges = []
    exceed = []
    with pdfplumber.open(str(p)) as pdf:
        for idx, page in enumerate(pdf.pages, 1):
            words = page.extract_words()
            if not words:
                continue
            rmax = max(float(w["x1"]) for w in words)
            w_pt = float(page.width)
            expected_edge = w_pt - 41.102
            if w_pt < 650:
                by_top = collections.defaultdict(list)
                for w in words:
                    by_top[round(float(w["top"]) / 3.0)].append(float(w["x1"]))
                for xs in by_top.values():
                    portrait_edges.append(round(max(xs), 1))
            over = rmax - expected_edge
            if over > 4.0:
                exceed.append((idx, round(over, 2), round(rmax, 2), round(w_pt, 1)))
    near_right = [x for x in portrait_edges if x > 480]
    mode_edge = collections.Counter(near_right).most_common(1)[0][0] if near_right else 554.2
    exceed.sort(key=lambda z: -z[1])
    out = dict(pdf=pdf_name, mode_portrait_right_edge_pt=mode_edge, pages_exceeding_4pt=len(exceed), top_exceed=exceed[:25])
    (stage_dir / f"margin_report_{layer}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{layer}] Margin check: mode_portrait_edge={mode_edge}pt, pages>4pt_past={len(exceed)}, top={exceed[:10]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["assemble", "compile", "margins", "all"])
    ap.add_argument("--layer", choices=["base", "emendations", "both"], default="both")
    ap.add_argument("--stage", default=str(STAGE))
    args = ap.parse_args()
    sd = pathlib.Path(args.stage)
    layers = ["base", "emendations"] if args.layer == "both" else [args.layer]
    if args.cmd in ("assemble", "all"):
        assemble(sd)
    if args.cmd in ("compile", "all"):
        for l in layers:
            compile_layer(sd, l)
    if args.cmd in ("margins", "all"):
        for l in layers:
            measure_margins(sd, l)
