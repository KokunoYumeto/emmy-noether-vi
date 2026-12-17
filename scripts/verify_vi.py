#!/usr/bin/env python3
"""Verification and record-keeping harness for Job 8 (Emmy Noether -> Vietnamese, S8).
Stored strictly in conversation scratch directory so the working root holds ONLY required deliverables.
"""
from collections import Counter
import datetime
import difflib
import json
import os
import pathlib
import re
import statistics
import sys
import time
import unicodedata

ROOT = pathlib.Path(r"C:\Users\Floris\Documents_bulk\noether_id_tr_vi_20261217")
UNITS_DIR = ROOT / "units"
OUT_DIR = ROOT / "out" / "vi"
UNITS_JSON = ROOT / "units.json"
PROGRESS_TSV = ROOT / "PROGRESS_vi.tsv"
CHECK_EVENTS_TSV = ROOT / "CHECK_EVENTS.tsv"
OPEN_DECISIONS_MD = ROOT / "OPEN_DECISIONS.md"
GLOSSARY_TSV = ROOT / "GLOSSARY_vi.tsv"

HUB = pathlib.Path(r"C:\Users\Floris\Documents\noether_hub_20261025")
REF_EDITIONS = [
    HUB / "r12/releases/en/05-noether-en-emendations.tex",
    HUB / "r12/releases/fr/05-noether-fr-emendations.tex",
    HUB / "r12/releases/es/05-noether-es-emendations.tex",
    HUB / "r12/releases/ru/05-noether-ru-emendations.tex",
    HUB / "r12/releases/ja/05-noether-ja-emendations.tex",
    HUB / "r12/releases/zh-Hans/05-noether-zh-Hans-emendations.tex",
]

WHO = "Gemini 4 Neon (Google) at extra high effort, session main, Job 8"
NL = "\n"

MATH_ENV = r"equation|align|gather|multline|eqnarray|displaymath|alignat|flalign"
SRC_DISPLAY = re.compile(r"\\src(displaytwo|displayblock|numdisplay|display)(?![A-Za-z@])")
TEXTBOX = re.compile(r"\\(text|mbox|textrm|hbox|textit|textup|textnormal)\s*\{")
NOTE_IN_MATH = re.compile(r"\\(srcfntext|srcfn|footnote)(?![A-Za-z@])")
NONTEXT = re.compile(
    r"\\(?:begin|end|label|ref|eqref|pageref|cite|srcfnmark|setcounter|addtocounter|hspace\*?|vspace\*?|rule|"
    r"renewcommand|newcommand|providecommand|def|let|makeatletter|makeatother|hypertarget|pdfbookmark|"
    r"setlength|hangindent|hangafter|NoetherNavAnchor|editionentry|editionpartentry)"
    r"\s*(?:\[[^\]]*\])?\s*\{[^{}]*\}"
)
UMATH = re.compile(
    r"[\u0370-\u03ff\u2070-\u209f\u00b2\u00b3\u00b9\u2190-\u21ff\u2200-\u22ff\u2100-\u214f"
    r"\u27c0-\u27ef\u2980-\u2aff\u00b1\u00d7\u00f7\u00ac\u2032\u2033]"
)
PLACEHOLDER = re.compile(
    r"unchanged|as above|see the German|\[\.\.\.\]|\[untranslated\]|translator'?s?\s+note|"
    r"người dịch|xem bản tiếng Đức|xem bản gốc|như trên\s*\(bản gốc\)|\[chưa dịch\]|\[lược bỏ\]|\bTODO\b|\bTBD\b",
    re.I,
)

# German words never valid as standalone Vietnamese words (excluding Vietnamese words like 'so', 'in', 'im', 'am', 'an', 'do', 'da', 'ban', 'van', 'hat', 'den', 'man', 'ba', 'la', 'le', 'ma', 'me', 'mi', 'mu', 'na', 'ne', 'ni', 'no', 'nu', 'sa', 'se', 'si', 'su', 'ta', 'te', 'ti', 'to', 'tu', 'xa', 'xe', 'xi', 'xo', 'xu')
GERMAN_STOP = set(
    "und der die das ist nicht wird werden welche welcher welches welchem welchen auch sich mit dass daß "
    "für von zu dem des eine einer eines einem ein wenn oder aber nur noch nach über unter durch also bei "
    "aus auf wir sie zum zur sind sein kann können gilt folgt diese dieser dieses diesem diesen ihre ihr "
    "ihrem ihren ihrer ihres sei seien war wäre wurde würden wurden muß muss müssen läßt lässt soll sollen "
    "dabei dadurch dafür daher damit dann daraus darin darum dazu denn deren dessen doch dort eben ebenso "
    "einige erst etwa falls ferner folglich ganz geben gegen genau gerade gibt gleich haben hier hieraus "
    "hierbei hierfür hinsichtlich ihm ihn ihnen immer indem infolge insbesondere jede jedem jeden jeder "
    "jedes jedoch jetzt kein keine keinem keinen keiner keines kleiner leicht liegt machen mehr mein meine "
    "meiner mittels nämlich neben nichts nun oben obige ohne resp schon sehr selbst setzen siehe sobald "
    "sodann sodaß sodass sofort sogar solch solche solcher solches somit sondern sonst sowie sowohl später "
    "stets überall überhaupt übrigen umgekehrt uns unser unsere unserer unserm vermöge vielmehr vom vor "
    "voraus vorher während wann was weder wegen weil weit weiter weitere wesentliche wesentlich wie wieder "
    "wiederum wirklich wobei wodurch wofür wohl woraus worin zeigt zuerst zugleich zunächst zusammen zwar "
    "zwei zwischen bzw usw vgl vergl satz beweis körper ring ideal modul gleichung gruppe funktion polynom "
    "darstellung ordnung summe produkt teiler vielfaches zahl reihe bereich klasse kette spur rang stelle "
    "wert fall teil grund weise hilfssatz folgerung zusatz bemerkung anmerkung beispiel einleitung "
    "voraussetzung behauptung umkehrung eindeutigkeit existenz gesamtheit menge erweiterung zerlegung "
    "reduktion faltung überschiebung formenreihe reduzent polare unbestimmte veränderliche koeffizienten "
    "restklasse restklassenring primideal primärideal hauptideal einheitsideal nullideal linksideal "
    "rechtsideal zerfällungskörper zahlkörper funktionenkörper quotientenkörper integritätsbereich "
    "polynombereich ringbereich koeffizientenbereich faktorensystem darstellungsmodul operatorenbereich "
    "teilerkettensatz kompositionsreihe elementarteiler diskriminante resultante differenz abbildung "
    "zuordnung äquivalenz isomorphismus homomorphismus automorphismus charakteristik normalteiler "
    "untergruppe unterring unterkörper teilkörper oberkörper grundkörper grundform hauptordnung "
    "maximalordnung divisionsalgebra gruppenring matrizenring zentrum".split()
)

# Inside \text{...}/\mbox{...} in math mode, check German words too
GERMAN_IN_TEXTBOX = set(
    "und oder für mit von aus bei durch wenn dann also ist sind nicht resp bzw usw vgl vergl faltung satz fall "
    "denn aber nur noch nach über unter gegen ohne bis alle jedes jeder jede ein eine einer eines einem "
    "einen der die das dem des wo wie als zum zur vom beim hier dort etwa ganz stets gleich falls "
    "ebenso sowie sowohl weder noch statt wegen infolge gemäß mittels zwischen vor hinter neben außer "
    "innerhalb außerhalb links rechts oben unten erste zweite dritte letzte anfang ende summe produkt "
    "beweis hilfssatz folgerung zusatz".split()
)
GERMAN_ABBREV_RE = re.compile(r"(?<!\\)\b(?:d\.\s*h\.|z\.\s*B\.|u\.\s*s\.\s*w\.|s\.\s*o\.|s\.\s*u\.)")

# Proper names, cities, journals, publishers, historical non-German Latin/French/Italian words allowed outside cited titles
ALLOWED_PROPER = set(
    "göttingen zürich könig kürschák möbius plücker schläfli gröbner köthe pólya szegő gauß preuß "
    "bézout cavaillès øystein tübingen würzburg münchen nürnberg österreich königsberg münster kärnten "
    "böhmen schönflies lötzbeyer löwy loewy hölder lüroth kneser böttcher müller schützenberger stöhr "
    "jürgens rösler böhm wüst kühne grün dörge kähler köhler prüfer hückel büchner hübsch schröder "
    "strömgren börner körner löffler föppl röntgen gödel schlömilch mössner götze stückrath bürgi "
    "pöschl röhrl töpfer büchi nöther süß fuß weiß reiß heß voß strauß meißner weißenborn weitzenböck "
    "stäckel hänsch bäcklund mäkinen bäuerle schäfer jäger krämer väterlein nägeli gäbler wächter "
    "färber sänger lämmel bär bärenreiter crelle teubner vieweg springer annalen sozietät encyklopädie "
    "kongreß physikal mediz berichte jahresbericht jahresberichte nachrichten sitzungsberichte "
    "abhandlungen monatshefte mathematische zeitschrift verlag gordan noether hilbert dedekind "
    "kronecker hensel steinitz brauer hasse schur frobenius artin krull hentzelt kapferer schmeidler "
    "kerschensteiner mertens clebsch study riemann weber klein lie engel lagrange galois abel gauss "
    "dirichlet kummer hurwitz minkowski ostrowski deuring fraenkel hermann speiser wedderburn dickson "
    "albert ore fricke rutherford maisano pascal sylvester cayley brioschi aronhold bianchi enriques "
    "severi castelnuovo poincaré cartan jordan sylow burnside molien maschke lasker macaulay jacobi "
    "euler fermat weyl witt chevalley tsen shoda takagi furtwängler herbrand zorn fitting remak "
    "schmidt hopkins levitzki jacobson skolem bauer fekete landau scholz reichardt waerden erlangen "
    "leipzig berlin braunschweig heidelberg breslau halle jena bonn marburg freiburg frankfurt wien "
    "basel bern prag warschau moskau bologna napoli palermo roma paris cambridge oxford london "
    "princeton chicago new york boston harvard göttingische kgl akad wiss ges nachr sitz ber dmv "
    "reine angew math journ giorn rend circ mat accademia delle scienze fisiche matematiche "
    "actualités scientifiques industrielles rec soc moscou atti congresso verhandl intern "
    "encyclopädie enzyklopädie dissertation habilitationsschrift kaiserl akademie wissenschaften "
    "hermanns gordans hilberts dedekinds kroneckers hensels steinitz' brauers hasses schurs "
    "frobenius' artins krulls hentzelts kapferers schmeidlers webers kleins lies lagranges "
    "galois' abels riemanns maisanos pascals studys mertens' clebschs noethers weyls witts "
    "lipschitz lipschitz' kählers prüfers kummers dirichlets hurwitz' minkowskis ostrowskis "
    "deurings speisers wedderburns dicksons alberts ores frickes laskers macaulays jacobis "
    "eulers fermats sylows burnsides moliens maschkes loewys jordans cartans poincarés "
    "hölders lüroths knesers schröders gödels landaus shodas takagis furtwänglers herbrands "
    "fittings remaks schmidts köthes gröbners schönflies' plückers möbius' schläflis "
    "französische englische italienische lateinische göttinger erlanger berliner leipziger "
    "münchener wiener züricher pariser londoner bologneser "
    "graßmann grassmann graßmanns grassmanns sächs ausdehnungslehre wellstein brill lindemann "
    "weierstraß weierstrass christoffel ricci hamel lorentz einstein lebesgue zermelo fischer".split()
)

def decode_tex_accents(s):
    s = re.sub(r'\\"\{?a\}?', 'ä', s)
    s = re.sub(r'\\"\{?o\}?', 'ö', s)
    s = re.sub(r'\\"\{?u\}?', 'ü', s)
    s = re.sub(r'\\"\{?A\}?', 'Ä', s)
    s = re.sub(r'\\"\{?O\}?', 'Ö', s)
    s = re.sub(r'\\"\{?U\}?', 'Ü', s)
    s = re.sub(r'\\ss(?![A-Za-z])(?:\{\})?', 'ß', s)
    return s

_REF_WORDS_CACHE = None


def esc(t, i):
    n, j = 0, i - 1
    while j >= 0 and t[j] == "\\":
        n += 1
        j -= 1
    return n % 2 == 1


def group_end(t, j):
    d, k, n = 0, j, len(t)
    while k < n:
        ch = t[k]
        if ch == "\\":
            k += 2
            continue
        if ch == "%":
            e = t.find("\n", k)
            k = n if e < 0 else e + 1
            continue
        if ch == "{":
            d += 1
        elif ch == "}":
            d -= 1
            if d == 0:
                return k
        k += 1
    return n - 1


def math_segments(t):
    out, i, n = [], 0, len(t)
    while i < n:
        c = t[i]
        if c == "%" and not esc(t, i):
            j = t.find("\n", i)
            i = n if j < 0 else j + 1
            continue
        m = SRC_DISPLAY.match(t, i)
        if m and not esc(t, i):
            j = m.end()
            ws = re.compile(r"\s*")
            if m.group(1) == "numdisplay":
                j = ws.match(t, j).end()
                if j < n and t[j] == "[":
                    j = t.find("]", j) + 1
            j = ws.match(t, j).end()
            if j < n and t[j] == "{":
                e = group_end(t, j)
                out += [(j + 1 + s2, j + 1 + e2, k2, c2) for s2, e2, k2, c2 in math_segments(t[j + 1:e])]
                j = e + 1
            for _ in range(2 if m.group(1) == "displaytwo" else 1):
                j = ws.match(t, j).end()
                if j < n and t[j] == "{":
                    e = group_end(t, j)
                    out.append((j, e + 1, "display", t[j + 1:e]))
                    j = e + 1
            i = max(j, i + 1)
            continue
        m = re.compile(r"\\begin\{((?:%s)\*?)\}" % MATH_ENV).match(t, i)
        if m and not esc(t, i):
            end_tok = "\\end{%s}" % m.group(1)
            e = t.find(end_tok, m.end())
            e = n if e < 0 else e + len(end_tok)
            out.append((i, e, "display", t[m.end():e - len(end_tok)]))
            i = e
            continue
        for op, cl, kind in (("\\[", "\\]", "display"), ("$$", "$$", "display"), ("\\(", "\\)", "inline"), ("$", "$", "inline")):
            if t.startswith(op, i) and not esc(t, i):
                j = i + len(op)
                while j < n:
                    if t.startswith(cl, j) and not esc(t, j):
                        break
                    if t[j] == "%" and not esc(t, j):
                        k = t.find("\n", j)
                        j = n if k < 0 else k
                        continue
                    j += 1
                out.append((i, min(n, j + len(cl)), kind, t[i + len(op):j]))
                i = min(n, j + len(cl))
                break
        else:
            i += 1
    return out


def extract_textboxes(s):
    """Return list of textbox contents inside math string s."""
    boxes = []
    i = 0
    while i < len(s):
        m = TEXTBOX.match(s, i)
        if m:
            e = group_end(s, m.end() - 1)
            boxes.append(s[m.end():e])
            i = e + 1
        else:
            i += 1
    return boxes


def math_tokens(s):
    out, i = [], 0
    s = re.sub(r"(?<!\\)%[^\n]*", "", s)
    while i < len(s):
        m = TEXTBOX.match(s, i)
        if m:
            e = group_end(s, m.end() - 1)
            inner = s[m.end():e]
            # preserve any nested inline math inside \text{...}
            nested = [math_tokens(c2) for _, _, _, c2 in math_segments(inner)]
            out.append("\\%s{%s}" % (m.group(1), "|".join("".join(x) for x in nested)))
            i = e + 1
            continue
        m = re.compile(r"\\[A-Za-z@]+|\\.").match(s, i)
        if m:
            out.append(m.group(0))
            i = m.end()
            continue
        if not s[i].isspace():
            out.append(s[i])
        i += 1
    return tuple(out)


def split_notes(c):
    out, notes, i = [], [], 0
    for m in NOTE_IN_MATH.finditer(c):
        if m.start() < i or esc(c, m.start()):
            continue
        j = m.end()
        nargs = 1 if m.group(1) == "footnote" else 2
        ok = True
        for a in range(nargs):
            while j < len(c) and c[j].isspace():
                j += 1
            if m.group(1) == "footnote" and j < len(c) and c[j] == "[":
                j = c.find("]", j) + 1
                while j < len(c) and c[j].isspace():
                    j += 1
            if j >= len(c) or c[j] != "{":
                ok = False
                break
            e = group_end(c, j)
            if a == nargs - 1:
                out.append(c[i:j + 1])
                notes.append(c[j + 1:e])
                i = e
            j = e + 1
        if not ok:
            continue
    out.append(c[i:])
    return "".join(out), notes


def outside_math(t, preserve_newlines=False):
    segs = math_segments(t)
    if not segs:
        return t
    parts = []
    pos = 0
    for s, e, k, c in segs:
        if s > pos:
            parts.append(t[pos:s])
        if preserve_newlines:
            nl_cnt = t.count("\n", s, e)
            parts.append((" " + ("\n" * nl_cnt) + " ") if nl_cnt else " ")
        else:
            parts.append(" ")
        if e > pos:
            pos = e
    if pos < len(t):
        parts.append(t[pos:])
    return "".join(parts)


def no_textbox_words(line):
    out, i = [], 0
    for m in TEXTBOX.finditer(line):
        if m.start() < i:
            continue
        e = group_end(line, m.end() - 1)
        out.append(line[i:m.end()] + "}")
        i = e + 1
    out.append(line[i:])
    return "".join(out)


def formula_line(line):
    line_no_notes, _ = split_notes(line)
    return re.sub(r"[,.;:]+$", "", no_textbox_words(line_no_notes).rstrip()).rstrip()


def has_words(line):
    t = re.sub(r"(?<!\\)%.*$", "", line)
    for s, e, k, c in reversed(math_segments(t)):
        t = t[:s] + " " + t[e:]
    for _ in range(3):
        t = NONTEXT.sub(" ", t)
    t = re.sub(r"\\[A-Za-z@]+\*?", " ", t)
    return bool(re.search(r"[^\W\d_]{2,}", t))


CACHE_FILE = pathlib.Path(__file__).resolve().parent / "ref_words_cache_v5.json"


def ref_edition_words():
    global _REF_WORDS_CACHE
    if _REF_WORDS_CACHE is None:
        if CACHE_FILE.exists():
            _REF_WORDS_CACHE = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        else:
            WORD = re.compile(r"[A-Za-zÄÖÜäöüß]+")
            _REF_WORDS_CACHE = []
            for p in REF_EDITIONS:
                if p.exists():
                    txt = decode_tex_accents(p.read_text(encoding="utf-8"))
                    txt = re.sub(r"(?<!\\)%[^\n]*", "", txt)
                    txt = re.sub(r"(?<!\\)\\\([^\n]*?(?<!\\)\\\)", " ", txt)
                    txt = re.sub(r"(?<!\\)\$(?:[^$\\\n]|\\.)*?(?<!\\)\$", " ", txt)
                    cleaned = re.sub(r"\\[A-Za-z@]+\*?", " ", txt)
                    _REF_WORDS_CACHE.append(" " + " ".join(w.lower().replace("ß", "ss") for w in WORD.findall(cleaned)) + " ")
            CACHE_FILE.write_text(json.dumps(_REF_WORDS_CACHE, ensure_ascii=False), encoding="utf-8")
    return _REF_WORDS_CACHE


def count_footnotes(t):
    t = re.sub(r"(?<!\\)%[^\n]*", "", t)
    counts = {}
    for cmd in ("footnote", "footnotemark", "footnotetext", "srcfn", "srcfnmark", "srcfntext", "NoetherSrcNote"):
        counts[cmd] = len(re.findall(r"\\%s(?![A-Za-z@])" % cmd, t))
    return counts


def count_envs(t):
    t = re.sub(r"(?<!\\)%[^\n]*", "", t)
    beg = Counter()
    end = Counter()
    for m in re.finditer(r"\\(begin|end)\{([^{}]*)\}", t):
        (beg if m.group(1) == "begin" else end)[m.group(2)] += 1
    return beg, end


def brace_balance(t):
    t = re.sub(r"(?<!\\)%[^\n]*", "", t)
    t = t.replace("\\{", "").replace("\\}", "")
    return t.count("{") - t.count("}")


def extract_refs_labels(t):
    t = re.sub(r"(?<!\\)%[^\n]*", "", t)
    out = {}
    for cmd in ("label", "ref", "eqref", "cite"):
        out[cmd] = Counter(re.findall(r"\\%s(?:\[[^\]]*\])?\{([^{}]*)\}" % cmd, t))
    return out


# Running-text letter counter matching measure_translations.py
DROP_ARGS = re.compile(
    r"\\(addcontentsline\{[^{}]*\}\{[^{}]*\}|pdfbookmark(\[[^\]]*\])?\{(?:[^{}]|\{[^{}]*\})*\}|label|ref|eqref|pageref|"
    r"url|nolinkurl|hypertarget|NoetherNavAnchor\{[^{}]*\}|editionentry|editionpartentry|setcounter\{[^{}]*\}|"
    r"addtocounter\{[^{}]*\}|includegraphics(\[[^\]]*\])?|vspace\*?|hspace\*?|phantom|hphantom|vphantom|"
    r"rule(\[[^\]]*\])?\{[^{}]*\}|setlength\{[^{}]*\}|pagenumbering|thispagestyle|pagestyle|enlargethispage|"
    r"selectlanguage|begin\{[^{}]*\}(\[[^\]]*\])?|end)\{(?:[^{}]|\{[^{}]*\})*\}"
)
NOTE_CMD = re.compile(r"\\(srcfn|srcfntext|NoetherSrcNote)(?![a-zA-Z])\s*\{|\\(footnote|footnotetext)(?![a-zA-Z])\s*(\[[^\]]*\])?\s*\{")


def pull_notes(t):
    notes = []
    while True:
        m = NOTE_CMD.search(t)
        if not m:
            break
        j = group_end(t, m.end() - 1) + 1
        if m.group(1):
            k = j
            while k < len(t) and t[k].isspace():
                k += 1
            if k < len(t) and t[k] == "{":
                e = group_end(t, k) + 1
                notes.append(t[k + 1:e - 1])
                j = e
        else:
            notes.append(t[m.end():j - 1])
        t = t[:m.start()] + " " + t[j:]
    return t, notes


def count_letters(t):
    t = re.sub(r"(?<!\\)%[^\n]*", "", t)
    t, notes = pull_notes(t)
    t = t + "\n" + "\n".join(notes)
    t = outside_math(t)
    t = DROP_ARGS.sub(" ", t)
    t = re.sub(r"\\[a-zA-Z@]+\*?", " ", t)
    return sum(1 for c in t if unicodedata.category(c).startswith("L"))


def detect_german_left(de, tr):
    """Detect German words left outside math (excluding kept cited titles & proper names) AND inside \\text{...}."""
    WORD = re.compile(r"[A-Za-zÄÖÜäöüß]+")
    refs = ref_edition_words()
    de_no_c = re.sub(r"(?<!\\)%[^\n]*", "", de)
    tr_no_c = re.sub(r"(?<!\\)%[^\n]*", "", tr)
    de_out_lines = outside_math(de_no_c, preserve_newlines=True).split("\n")
    tr_out_lines = outside_math(tr_no_c, preserve_newlines=True).split("\n")
    findings = []
    pairs = list(zip(de_out_lines, tr_out_lines)) if len(de_out_lines) == len(tr_out_lines) else [(outside_math(de_no_c), outside_math(tr_no_c))]
    for idx, (dl_out, tl_out) in enumerate(pairs, 1):
        for _ in range(3):
            tl_out = NONTEXT.sub(" ", tl_out)
            dl_out = NONTEXT.sub(" ", dl_out)
        tl_dec = decode_tex_accents(tl_out)
        dl_dec = decode_tex_accents(dl_out)
        tl_clean = re.sub(r"\\[A-Za-z@]+\*?", " ", tl_dec)
        dl_clean = re.sub(r"\\[A-Za-z@]+\*?", " ", dl_dec)
        words = WORD.findall(tl_clean)
        dwords = WORD.findall(dl_clean)
        if not words:
            continue
        wlow = [w.lower() for w in words]
        dlow = [w.lower() for w in dwords]
        # Mark words belonging to verbatim cited titles / journal strings present in both DE and EN/FR/ES editions (case-insensitive)
        drop = set()
        sm = difflib.SequenceMatcher(None, dlow, wlow, autojunk=False)
        for a, b, n in sm.get_matching_blocks():
            if n < 2:
                continue
            i = b
            while i < b + n:
                best = 0
                for j in range(b + n, i + 1, -1):
                    run = " %s " % " ".join(x.replace("ß", "ss") for x in wlow[i:j])
                    if any(run in rw for rw in refs):
                        best = j
                        break
                if best:
                    drop.update(range(i, best))
                    i = best
                else:
                    i += 1
        dlow_set = set(dlow)
        for pos, w in enumerate(words):
            if pos in drop:
                continue
            wl = wlow[pos]
            if wl in ALLOWED_PROPER:
                continue
            if len(w) <= 1:
                continue
            has_german_char = bool(re.search(r"[äöüÄÖÜß]", w))
            is_german_word = wl in GERMAN_STOP
            if has_german_char or is_german_word:
                # Single capitalized proper name / single-word title kept verbatim in DE and EN/FR/ES
                if w[0].isupper() and wl in dlow_set and not is_german_word and any((" " + wl.replace("ß", "ss") + " ") in rw for rw in refs):
                    continue
                findings.append((idx, w, "outside_math"))
        for m in GERMAN_ABBREV_RE.finditer(tl_clean):
            findings.append((idx, m.group(0), "german_abbrev"))
        if "\\glqq" in tl_out or "\\grqq" in tl_out or ",," in tl_out:
            findings.append((idx, "german_quote", "german_quote"))

    # Also check German words left inside \text{...}/\mbox{...} in math segments
    for s, e, k, c in math_segments(tr):
        ln = tr.count("\n", 0, s) + 1
        c_no_notes, _ = split_notes(c)
        for box in extract_textboxes(c_no_notes):
            box_out = outside_math(box)
            box_clean = re.sub(r"\\[A-Za-z@]+\*?", " ", box_out)
            for w in WORD.findall(box_clean):
                wl = w.lower()
                if wl in ALLOWED_PROPER:
                    continue
                if wl in GERMAN_IN_TEXTBOX or re.search(r"[äöüÄÖÜß]", w):
                    findings.append((ln, w, "in_textbox"))
            for m in GERMAN_ABBREV_RE.finditer(box_clean):
                findings.append((ln, m.group(0), "in_textbox_abbrev"))
    return findings


def load_progress():
    if not PROGRESS_TSV.exists():
        return {}
    rows = {}
    lines = PROGRESS_TSV.read_text(encoding="utf-8").splitlines()
    for l in lines[1:]:
        if not l.strip():
            continue
        parts = l.split("\t")
        if len(parts) >= 8:
            rows[parts[0]] = parts
    return rows


def current_lang_ratio(exclude_uid=None):
    rows = load_progress()
    ratios = []
    for uid, parts in rows.items():
        if uid == exclude_uid or parts[1] != "checked":
            continue
        m = re.match(r"([0-9.]+)", parts[6])
        if m:
            ratios.append(float(m.group(1)))
    if not ratios:
        return None, 0
    return statistics.median(ratios), len(ratios)


def check_unit(uid, strict_inline_order=True):
    de_path = UNITS_DIR / f"{uid}.de.tex"
    vi_path = OUT_DIR / f"{uid}.vi.tex"
    if not vi_path.exists():
        return {"uid": uid, "passed": False, "errors": ["output file missing"], "outlier": False}

    de = de_path.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
    tr = vi_path.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
    dl = de.split(NL)
    tl = tr.split(NL)

    errors = []

    # 0. Line count & code fences
    if tr.startswith("```") or tr.endswith("```"):
        errors.append("markdown code fence present")
    if len(dl) != len(tl):
        errors.append(f"line_count(de={len(dl)},vi={len(tl)})")

    # 1. Math segments in order
    D = math_segments(de)
    T = math_segments(tr)

    def normalize_segs(segs):
        toks = []
        note_toks = []
        for s, e, k, c in segs:
            c2, ns = split_notes(c)
            toks.append((k, math_tokens(c2)))
            note_toks.append([math_tokens(x[3]) for n in ns for x in math_segments(n)])
        return toks, note_toks

    dt, dn = normalize_segs(D)
    tt, tn = normalize_segs(T)

    math_problems = []
    if len(dt) != len(tt):
        math_problems.append(f"count(de={len(dt)},vi={len(tt)})")
    else:
        for i, ((dk, dtok), (tk, ttok)) in enumerate(zip(dt, tt)):
            if dk != tk or dtok != ttok:
                ln_de = de.count("\n", 0, D[i][0]) + 1
                ln_vi = tr.count("\n", 0, T[i][0]) + 1
                math_problems.append(
                    f"seg#{i+1}@L{ln_de}/{ln_vi}({dk}/{tk}: de={''.join(dtok)[:50]} | vi={''.join(ttok)[:50]})"
                )
                if len(math_problems) >= 5:
                    break
        if not math_problems and dn != tn:
            for i in range(len(dn)):
                if Counter(dn[i]) != Counter(tn[i]):
                    math_problems.append(f"note_math_in_seg#{i+1}")
                    break

    # Check formula-only lines unchanged (modulo textboxes and trailing punctuation), using doc-level math mask
    if len(dl) == len(tl):
        de_no_c = re.sub(r"(?<!\\)%[^\n]*", "", de)
        de_out_lines = outside_math(de_no_c, preserve_newlines=True).split("\n")
        # Identify lines that start or end inside a line-spanning math segment (skip strict single-line compare on them)
        wrapped_lines = set()
        for s, e, k, c in D:
            if k == "inline":
                l1 = de.count("\n", 0, s)
                l2 = de.count("\n", 0, e)
                if l2 > l1:
                    for x in range(l1, l2 + 1):
                        wrapped_lines.add(x)
        changed_formula_lines = []
        for i in range(len(dl)):
            if i in wrapped_lines:
                continue
            out_i = de_out_lines[i]
            for _ in range(3):
                out_i = NONTEXT.sub(" ", out_i)
            out_i = re.sub(r"\\[A-Za-z@]+\*?", " ", out_i)
            line_has_words = bool(re.search(r"[^\W\d_]{2,}", out_i) or GERMAN_ABBREV_RE.search(out_i))
            if not line_has_words and formula_line(dl[i]) != formula_line(tl[i]):
                changed_formula_lines.append(i + 1)
        if changed_formula_lines:
            math_problems.append(f"non_word_lines_changed={changed_formula_lines[:8]}")

    math_equal = "equal" if not math_problems else "diff:" + "; ".join(math_problems[:3])
    if math_problems:
        errors.append("math:" + "; ".join(math_problems[:3]))

    # 2. Footnotes, environments, braces, labels/refs/cites
    fn_de, fn_tr = count_footnotes(de), count_footnotes(tr)
    beg_de, end_de = count_envs(de)
    beg_tr, end_tr = count_envs(tr)
    br_de, br_tr = brace_balance(de), brace_balance(tr)
    rl_de, rl_tr = extract_refs_labels(de), extract_refs_labels(tr)

    struct_errs = []
    if fn_de != fn_tr:
        diff_fn = {k: (fn_de[k], fn_tr[k]) for k in fn_de if fn_de[k] != fn_tr[k]}
        struct_errs.append(f"fn_mismatch={diff_fn}")
    if beg_de != beg_tr or end_de != end_tr:
        struct_errs.append(f"env_mismatch(de={dict(beg_de)}/{dict(end_de)},vi={dict(beg_tr)}/{dict(end_tr)})")
    if br_de != br_tr:
        struct_errs.append(f"brace_balance(de={br_de},vi={br_tr})")
    if rl_de != rl_tr:
        diff_rl = {k: (dict(rl_de[k]), dict(rl_tr[k])) for k in rl_de if rl_de[k] != rl_tr[k]}
        struct_errs.append(f"ref_label_cite_mismatch={diff_rl}")
    # Also check empty lines where German had words (using doc-level outside-math mask)
    if len(dl) == len(tl):
        de_out_lines2 = outside_math(re.sub(r"(?<!\\)%[^\n]*", "", de), preserve_newlines=True).split("\n")
        emptied = []
        for i in range(len(dl)):
            oi = de_out_lines2[i]
            for _ in range(3):
                oi = NONTEXT.sub(" ", oi)
            oi = re.sub(r"\\[A-Za-z@]+\*?", " ", oi)
            if re.search(r"[^\W\d_]{2,}", oi) and not tl[i].strip():
                emptied.append(i + 1)
        if emptied:
            struct_errs.append(f"emptied_lines={emptied[:8]}")

    fn_tot_de = sum(fn_de.values())
    fn_tot_tr = sum(fn_tr.values())
    env_tot_de = sum(beg_de.values())
    env_tot_tr = sum(beg_tr.values())
    structure_ok = (
        f"ok(fn={fn_tot_tr}/{fn_tot_de},env={env_tot_tr}/{env_tot_de},brace={br_tr}/{br_de})"
        if not struct_errs
        else "fail:" + "; ".join(struct_errs[:3])
    )
    if struct_errs:
        errors.append("structure:" + "; ".join(struct_errs[:3]))

    # 3. German words left
    gl = detect_german_left(de, tr)
    gl_count = len(gl)
    if gl_count > 0:
        sample = [f"L{ln}:{w}({where})" for ln, w, where in gl[:10]]
        errors.append(f"german_left({gl_count}): " + ", ".join(sample))

    # 4. Unicode math outside math
    um_de = set(UMATH.findall(outside_math(de)))
    um_tr = [c for c in UMATH.findall(outside_math(tr)) if c not in um_de]
    um_count = len(um_tr)
    if um_count > 0:
        errors.append(f"unicode_math({um_count}): {sorted(set(um_tr))}")

    # Placeholders and added ellipses
    ph = [m.group(0) for m in PLACEHOLDER.finditer(tr) if m.group(0).lower() not in de.lower()]
    if ph:
        errors.append(f"placeholder:{ph[:5]}")
    dots_de = len(re.findall(r"\.\.\.|…", outside_math(de)))
    dots_tr = len(re.findall(r"\.\.\.|…", outside_math(tr)))
    if dots_tr > dots_de:
        errors.append(f"added_ellipses(de={dots_de},vi={dots_tr})")

    # 5. Length ratio vs language ratio
    de_letters = count_letters(de)
    vi_letters = count_letters(tr)
    ratio = vi_letters / max(1, de_letters)
    lang_med, lang_n = current_lang_ratio(exclude_uid=uid)
    outlier = False
    if de_letters >= 200:
        if lang_med is None or lang_n < 5:
            if ratio < 0.65 or ratio > 1.25:
                outlier = True
        else:
            if ratio < lang_med * 0.80 or ratio > lang_med * 1.22:
                outlier = True
    ratio_str = f"{ratio:.3f} (lang_med={lang_med:.3f},n={lang_n})" if lang_med is not None else f"{ratio:.3f} (lang_med=init,n=0)"

    return {
        "uid": uid,
        "passed": len(errors) == 0,
        "errors": errors,
        "math_equal": math_equal,
        "structure_ok": structure_ok,
        "german_left_count": gl_count,
        "german_left_details": gl[:20],
        "unicode_math_count": um_count,
        "de_letters": de_letters,
        "vi_letters": vi_letters,
        "ratio": round(ratio, 3),
        "lang_med": round(lang_med, 3) if lang_med is not None else None,
        "ratio_str": ratio_str,
        "outlier": outlier,
    }


def atomic_append(path: pathlib.Path, text: str):
    data = text.encode("utf-8")
    for _ in range(40):
        try:
            fd = os.open(str(path), os.O_WRONLY | os.O_APPEND)
            try:
                os.write(fd, data)
            finally:
                os.close(fd)
            return
        except PermissionError:
            time.sleep(0.15)
    raise RuntimeError(f"Could not atomically append to {path}")


def record_check_event(uid: str, check_type: str, outcome: str, date_str: str = None):
    if date_str is None:
        date_str = datetime.date.today().isoformat()
    safe_outcome = outcome.replace("\t", " ").replace("\n", " ").strip()
    line = f"vi.{uid}\t{date_str}\t{WHO}\t{check_type}\t{safe_outcome}\n"
    atomic_append(CHECK_EVENTS_TSV, line)


def write_progress_row(res: dict, state: str, date_str: str = None):
    assert state in ("checked", "redoing"), f"Invalid state: {state}"
    if date_str is None:
        date_str = datetime.date.today().isoformat()
    units_order = [u["uid"] for u in json.loads(UNITS_JSON.read_text(encoding="utf-8"))["units"]]
    header = "uid\tstate\tmath_equal\tstructure_ok\tgerman_left_count\tunicode_math_count\tlength_ratio_vs_lang\tdate"
    rows = load_progress()
    rows[res["uid"]] = [
        res["uid"],
        state,
        res["math_equal"].replace("\t", " "),
        res["structure_ok"].replace("\t", " "),
        str(res["german_left_count"]),
        str(res["unicode_math_count"]),
        res["ratio_str"].replace("\t", " "),
        date_str,
    ]
    out_lines = [header]
    for u in units_order:
        if u in rows:
            out_lines.append("\t".join(rows[u]))
    PROGRESS_TSV.write_text(NL.join(out_lines) + NL, encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: verify_vi.py <uid> [--record]")
        sys.exit(1)
    uid = sys.argv[1]
    do_record = "--record" in sys.argv
    res = check_unit(uid)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if do_record:
        if res["passed"]:
            write_progress_row(res, "checked")
            record_check_event(uid, "computation or formal certificate", "passed")
        else:
            write_progress_row(res, "redoing")
            record_check_event(uid, "computation or formal certificate", "failed: " + "; ".join(res["errors"]))
