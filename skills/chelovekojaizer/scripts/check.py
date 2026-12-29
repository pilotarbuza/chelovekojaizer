#!/usr/bin/env python3
"""Find AI-sounding patterns in Russian, English and Turkish text.

    check.py check draft.md                    list patterns and metrics
    check.py compare before.md after.md        verify that an edit kept the facts
    check.py calibrate texts/ -o base.json     build a baseline from human texts

Standard library only. The output is an editing aid, not proof of authorship.
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
LANGS = ("ru", "en", "tr")
WORD = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*")
URL = re.compile(r"https?://[^\s<>\"'»”)\]]+")
DOI = re.compile(r"\b10\.\d{4,9}/[^\s<>\"'»”)\]]+")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
NUMBER = re.compile(r"\d+(?:[ \u00a0\u202f]\d{3}(?!\d))+(?:[.,]\d+)?|\d+(?:[.,:/]\d+)*")
QUOTE = re.compile(r"«[^«»\n]+»|“[^“”\n]+”|„[^„“”\n]+[“”]|\"[^\"\n]+\"")
ABBREV = {
    "ru": "т е|т д|т п|т к|др|пр|г|гг|в|вв|рис|табл|стр|с|см|ср|им|ул|д|тыс|млн|млрд|руб|проф|акад",
    "en": "e g|i e|etc|vs|cf|al|Dr|Mr|Mrs|Ms|Prof|Inc|Ltd|St|Fig|No(?=\\.\\s?\\d)|pp|p|approx",
    "tr": "vb|vs|Dr|Prof|Doç|Av|Sn|örn|bkz|yy|s|No(?=\\.\\s?\\d)|Şti|Ltd|M Ö|M S",
}


def read(path):
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8-sig")


def detect_language(text):
    letters = [c for c in text.lower() if c.isalpha()]
    if not letters:
        return "en"
    if sum("а" <= c <= "я" or c == "ё" for c in letters) / len(letters) > 0.4:
        return "ru"
    words = set(re.findall(r"\w+", text.lower()))
    turkish = sum(c in "ışğçöü" for c in letters) / len(letters)
    common = len(words & {"ve", "bir", "bu", "için", "ile", "da", "de", "olarak", "çok"})
    return "tr" if turkish > 0.03 or common >= 3 else "en"


def blank(match):
    """Replace a match with spaces so that offsets and line numbers survive."""
    return re.sub(r"[^\n]", " ", match.group())


def without_code(text):
    text = re.sub(r"\A---\n.*?\n---(?=\n)", blank, text, flags=re.S)
    text = re.sub(r"^(```|~~~).*?^\1[^\n]*$", blank, text, flags=re.S | re.M)
    return re.sub(r"`[^`\n]+`", blank, text)


def prose_only(text):
    """Hide everything an editor must not rewrite: code, links, longer quotations."""
    text = without_code(text)
    for pattern in (URL, DOI, EMAIL):
        text = pattern.sub(blank, text)
    text = re.sub(r"^\s*>.*$", blank, text, flags=re.M)
    return QUOTE.sub(lambda m: blank(m) if len(WORD.findall(m.group())) >= 4 else m.group(), text)


def load_patterns(lang):
    patterns = []
    for name in ("common", lang):
        patterns += json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))["patterns"]
    return patterns


def find_patterns(text, lang):
    raw, prose = without_code(text), prose_only(text)
    findings = []
    for p in load_patterns(lang):
        flags = re.M | (0 if p.get("case") else re.I)
        # Links carry chatbot traces, so those rules must see the raw text.
        target = raw if p.get("raw") or p["category"] == "trace" else prose
        hits = list(re.finditer(p["regex"], target, flags))
        if len(hits) < p.get("min", 1):
            continue
        findings.append({
            "id": p["id"], "category": p["category"], "severity": p["severity"],
            "evidence": p["evidence"], "count": len(hits), "hint": p["hint"],
            "hits": [{"line": target.count("\n", 0, m.start() + len(m.group()) - len(m.group().lstrip())) + 1,
                      "text": " ".join(m.group().split())[:120]} for m in hits],
        })
    return sorted(findings, key=lambda f: (-f["severity"], -f["count"]))


def paragraphs(prose):
    """Running text only: no headings, list items or table rows."""
    result = []
    for block in re.split(r"\n\s*\n", prose):
        lines = [l for l in block.splitlines()
                 if l.strip() and not re.match(r"\s*(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|\|)", l)]
        joined = " ".join(" ".join(lines).split())
        if WORD.search(joined):
            result.append(joined)
    return result


def sentences(paragraph, lang):
    dot = "\u2024"  # stands in for a full stop that does not end a sentence
    s = re.sub(r"(?<=\d)\.(?=\d)", dot, paragraph)
    for abbr in ABBREV[lang].split("|"):
        s = re.sub(r"\b" + abbr.replace(" ", r"\.\s?") + r"\.", lambda m: m.group().replace(".", dot), s, flags=re.I)
    s = re.sub(r"\b([A-ZА-ЯЁÇĞİÖŞÜ])\.", r"\1" + dot, s)
    parts = re.split(r"(?<=[.!?…])[\"»”)]*\s+(?=[\"«“(—–-]*\s*[\wА-ЯЁ])", s)
    return [p for p in parts if WORD.search(p)]


def share(count, total, per=1):
    return round(per * count / total, 3) if total else 0.0


def count_triads(sents):
    """Lists of exactly three short items, with or without a conjunction before the last."""
    count = 0
    for sentence in sents:
        for part in re.split(r"[:;()—–]", sentence):
            items = re.split(r",\s*(?:(?:and|or|и|или|ve|veya)\s+)?|\s(?:and|or|и|или|ve|veya)\s", part.strip(" .!?…"))
            sizes = [len(WORD.findall(i)) for i in items]
            # The first item may carry the start of the sentence, so only the rest must be short.
            if len(items) == 3 and part.count(",") and all(1 <= s <= 2 for s in sizes[1:]) and 1 <= sizes[0] <= 6:
                count += 1
    return count


def metrics(text, lang):
    prose = prose_only(text)
    paras = paragraphs(prose)
    sents = [s for p in paras for s in sentences(p, lang)]
    lengths = [len(WORD.findall(s)) for s in sents]
    words = [w.lower() for w in WORD.findall(" ".join(paras))]
    plens = [len(WORD.findall(p)) for p in paras]
    n = len(words)
    lines = [l for l in without_code(text).splitlines() if l.strip()]
    running = " ".join(paras)
    result = {
        "words": n,
        "sentences": len(sents),
        "mean_sentence_words": round(statistics.mean(lengths), 1) if lengths else 0,
        # Too few sentences make the variation meaningless.
        "sentence_length_cv": round(statistics.pstdev(lengths) / statistics.mean(lengths), 3)
        if len(lengths) >= 8 else None,
        "paragraph_length_cv": round(statistics.pstdev(plens) / statistics.mean(plens), 3) if len(plens) >= 5 else None,
        "punctuation_per_100_words": share(len(re.findall(r"[.,;:!?…—–()«»\"“”]", running)), n, 100),
        "em_dashes_per_1000_words": share(running.count("—"), n, 1000),
        "triads_per_1000_words": share(count_triads(sents), n, 1000),
        "list_line_share": share(sum(bool(re.match(r"\s*(?:[-*+]|\d+[.)])\s", l)) for l in lines), len(lines)),
        "headings_per_1000_words": share(sum(bool(re.match(r"#{1,6}\s", l)) for l in lines), n, 1000),
    }
    suffix = {"en": r"\w{3,}(?:tion|tions|ment|ments|ness|ity|ities)$",
              "ru": r"\w{3,}(?:ние|ния|нию|нием|нии|ний|ость|ости|остью|ция|ции|цию|цией)$",
              "tr": r"\w{2,}(?:ması|mesi|masını|mesini|masına|mesine|masının|mesinin)$"}[lang]
    result["nominalizations_per_100_words"] = share(sum(bool(re.match(suffix, w)) for w in words), n, 100)
    if lang == "en":
        result["ing_tails_per_100_sentences"] = share(len(re.findall(r", (?:\w+ly )?\w{2,}ing\b", running)), len(sents), 100)
    if lang == "ru":
        result["participle_clauses_per_100_sentences"] = share(
            len(re.findall(r"(?:^|, )\w{3,}(?:ая|яя|уя|вая|ивши|вшись|ясь|вши)\b(?= )", running)), len(sents), 100)
    if lang == "tr":
        result["maktadir_sentence_share"] = share(
            sum(bool(re.search(r"m[ae]kt[ae](?:d[ıi]r(?:lar|ler)?)?[.!?…]*$", s.lower())) for s in sents), len(sents))
        result["arak_chain_sentences"] = sum(len(re.findall(r"\b\w{2,}(?:arak|erek)\b", s.lower())) >= 2 for s in sents)
    return result


def repeated_openers(text, lang):
    """Three or more consecutive sentences that start with the same word."""
    found = []
    for para in paragraphs(prose_only(text)):
        starts = [WORD.findall(s)[0].lower() for s in sentences(para, lang)]
        run = 1
        for i in range(1, len(starts) + 1):
            if i < len(starts) and starts[i] == starts[i - 1]:
                run += 1
                continue
            if run >= 3:
                found.append({"word": starts[i - 1], "run": run})
            run = 1
    return found


def analyse(text, lang, baseline=None):
    m = metrics(text, lang)
    findings = find_patterns(text, lang)
    markers = sum(f["count"] for f in findings if f["severity"] < 3 and f["category"] not in ("typography", "format"))
    m["markers_per_1000_words"] = share(markers, m["words"], 1000)
    report = {"language": lang, "metrics": m, "findings": findings, "repeated_openers": repeated_openers(text, lang)}
    if baseline:
        if baseline["language"] != lang:
            raise ValueError(f"baseline is for '{baseline['language']}', text is '{lang}'")
        report["outside_baseline"] = {
            k: {"value": m[k], "p5": r["p5"], "p95": r["p95"]}
            for k, r in baseline["ranges"].items()
            if m.get(k) is not None and not r["p5"] <= m[k] <= r["p95"]}
    return report


def percentile(values, q):
    values = sorted(values)
    pos = (len(values) - 1) * q
    low = int(pos)
    high = min(low + 1, len(values) - 1)
    return round(values[low] + (values[high] - values[low]) * (pos - low), 3)


def calibrate(folder, lang):
    collected, used = {}, 0
    for path in sorted(Path(folder).rglob("*")):
        if path.suffix.lower() not in (".txt", ".md"):
            continue
        m = analyse(read(path), lang)["metrics"]
        if m["words"] < 100:
            print(f"skipped, under 100 words: {path}", file=sys.stderr)
            continue
        used += 1
        for key, value in m.items():
            if key not in ("words", "sentences") and value is not None:
                collected.setdefault(key, []).append(value)
    if used < 20:
        raise ValueError(f"need at least 20 texts of 100+ words, found {used}")
    return {"language": lang, "texts": used,
            "ranges": {k: {"p5": percentile(v, .05), "p95": percentile(v, .95)} for k, v in collected.items()}}


def normal_number(token, lang):
    token = re.sub(r"[ \u00a0\u202f]", "", token)
    thousands = {"en": ",", "tr": "."}.get(lang)
    if thousands and re.fullmatch(r"\d{1,3}(?:" + re.escape(thousands) + r"\d{3})+(?:[.,]\d+)?", token):
        token = token.replace(thousands, "")
    return token.replace(",", ".") if re.fullmatch(r"\d+,\d+", token) else token


def facts(text, lang):
    links = {u.rstrip(".,;:") for u in URL.findall(text)} | {d.rstrip(".,;:") for d in DOI.findall(text)}
    links |= set(EMAIL.findall(text))
    plain = re.sub(r"^(\s*)\d+[.)](?=\s)", r"\1", text, flags=re.M)  # list numbering is not a fact
    for pattern in (URL, DOI, EMAIL):
        plain = pattern.sub(" ", plain)
    quotes = {" ".join(q[1:-1].split()).strip(".,") for q in QUOTE.findall(plain)}
    names = set()
    for para in re.split(r"\n", plain):
        for sentence in sentences(para, lang):
            for i, m in enumerate(WORD.finditer(sentence)):
                word = re.split(r"['’]", m.group())[0]
                if len(word) > 1 and (word.isupper() or (i > 0 and word[0].isupper() and word != "I")):
                    names.add(word)
    return {"numbers": {normal_number(x, lang) for x in NUMBER.findall(plain)},
            "links": links, "quotes": quotes, "names": names}


def same_name(name, text_words):
    """Compare by stem because Russian and Turkish inflect names."""
    stem = name.lower()[:max(3, len(name) - 3)] if len(name) > 3 else name.lower()
    return any(w.startswith(stem) for w in text_words)


def compare(before, after, lang, terms=()):
    old, new = facts(before, lang), facts(after, lang)
    words = {side: {w.lower() for w in WORD.findall(t)} for side, t in (("old", before), ("new", after))}
    result = {"lost": {}, "added": {}}
    for kind in ("numbers", "links", "quotes"):
        result["lost"][kind] = sorted(old[kind] - new[kind])
        result["added"][kind] = sorted(new[kind] - old[kind])
    result["lost"]["names"] = sorted(n for n in old["names"] if not same_name(n, words["new"]))
    result["added"]["names"] = sorted(n for n in new["names"] if not same_name(n, words["old"]))
    result["lost"]["terms"] = sorted(t for t in terms if t.lower() in before.lower() and t.lower() not in after.lower())
    result["ok"] = not any(result["lost"].values()) and not any(result["added"].values())
    return result


def print_report(r):
    print(f"Language: {r['language']}\n\nMetrics")
    for key, value in r["metrics"].items():
        print(f"  {key}: {'n/a (text too short)' if value is None else value}")
    if "outside_baseline" in r:
        print("\nOutside the human baseline (5th to 95th percentile)")
        for key, v in r["outside_baseline"].items():
            print(f"  {key}: {v['value']} (baseline {v['p5']} to {v['p95']})")
        if not r["outside_baseline"]:
            print("  none")
    print("\nFindings" if r["findings"] else "\nNo patterns found.")
    for f in r["findings"]:
        print(f"  [{ {3: 'TRACE', 2: 'fix', 1: 'weak'}[f['severity']] }] {f['id']} x{f['count']} (evidence {f['evidence']})")
        for hit in f["hits"][:5]:
            print(f"      line {hit['line']}: {hit['text']}")
        if f["count"] > 5:
            print(f"      ... {f['count'] - 5} more, see --json")
        print(f"      {f['hint']}")
    for o in r["repeated_openers"]:
        print(f"  [weak] {o['run']} sentences in a row start with '{o['word']}'")
    print("\nThese are editing hints. They do not show who wrote the text.")


def print_compare(r):
    for side in ("lost", "added"):
        for kind, items in r[side].items():
            for item in items:
                print(f"{side} {kind[:-1]}: {item}")
    print("OK: nothing lost, nothing added." if r["ok"] else
          "\nReview each line. Restore lost facts and remove any the source does not contain.")


def main(argv=None):
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")  # Windows consoles default to a legacy code page
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check", help="list patterns and metrics")
    c.add_argument("file", help="text file, or - for stdin")
    c.add_argument("--baseline", help="JSON made by 'calibrate'")
    c.add_argument("--strict", action="store_true", help="exit 1 when chatbot traces are found")
    d = sub.add_parser("compare", help="verify that an edit kept the facts")
    d.add_argument("before")
    d.add_argument("after")
    d.add_argument("--terms", help="file with one protected term per line")
    b = sub.add_parser("calibrate", help="build a baseline from human texts")
    b.add_argument("folder")
    b.add_argument("-o", "--output", required=True)
    for p in (c, d, b):
        p.add_argument("--lang", choices=LANGS, required=p is b)
    for p in (c, d):
        p.add_argument("--json", action="store_true")
    a = parser.parse_args(argv)
    try:
        if a.command == "calibrate":
            base = calibrate(a.folder, a.lang)
            Path(a.output).write_text(json.dumps(base, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Baseline from {base['texts']} texts saved to {a.output}")
            return 0
        if a.command == "check":
            text = read(a.file)
            baseline = json.loads(read(a.baseline)) if a.baseline else None
            r = analyse(text, a.lang or detect_language(text), baseline)
            print(json.dumps(r, ensure_ascii=False, indent=2)) if a.json else print_report(r)
            return int(a.strict and any(f["severity"] == 3 for f in r["findings"]))
        before, after = read(a.before), read(a.after)
        terms = [t.strip() for t in read(a.terms).splitlines() if t.strip()] if a.terms else []
        r = compare(before, after, a.lang or detect_language(before), terms)
        print(json.dumps(r, ensure_ascii=False, indent=2)) if a.json else print_compare(r)
        return int(not r["ok"])
    except (OSError, ValueError, KeyError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
