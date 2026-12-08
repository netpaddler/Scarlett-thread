#!/usr/bin/env python
"""Render the "Going deeper" narration for every stop in data/deeper.json.

For each stop the narration is: the stop title, the context paragraphs, each
passage (reference spelled out, then the verse text as written), then the
connections text. Text is normalized only as far as speech needs: Bible
references are spelled out ("Genesis, chapter 3, verse 15") so "3:15" is never
read as a clock time, numbered books are read "First Kings", and URLs,
bracketed citation markers and source lists are skipped.

Output: audio/<voice>/<stopid>.mp3 (mono MP3 via ffmpeg) and audio/manifest.json.
Resumable: files that already exist and are non-empty are skipped.

Usage (from the Kokoro venv):
  python tools/render_narration.py                      # render everything
  python tools/render_narration.py --dump               # print the narration scripts, no audio
  python tools/render_narration.py --only promise_seed  # render selected stops
  python tools/render_narration.py --bitrate 48k        # lower bitrate
  python tools/render_narration.py --manifest-only      # rebuild manifest from existing files

Options --repo (default ~/scarlet/Scarlett-thread) and --device (default cpu;
CPU is faster than MPS for Kokoro on this Mac).
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import time

SPEED = 0.95
SAMPLE_RATE = 24000
VOICES = {"heart": "af_heart", "michael": "am_michael"}
PARA_GAP = 0.65      # seconds of silence between paragraphs
REF_GAP = 0.35       # after a spoken passage reference
SECTION_GAP = 1.0    # after the title and between sections

BOOKS = [
    "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth",
    "Samuel", "Kings", "Chronicles", "Ezra", "Nehemiah", "Esther", "Job", "Psalms", "Psalm",
    "Proverbs", "Ecclesiastes", "Song of Songs", "Song of Solomon", "Isaiah", "Jeremiah",
    "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos", "Obadiah", "Jonah", "Micah",
    "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah", "Malachi",
    "Matthew", "Mark", "Luke", "John", "Acts", "Romans", "Corinthians", "Galatians",
    "Ephesians", "Philippians", "Colossians", "Thessalonians", "Timothy", "Titus", "Philemon",
    "Hebrews", "James", "Peter", "Jude", "Revelation",
]
# Common abbreviations, expanded before references are parsed.
ABBREV = {
    "Gen": "Genesis", "Ex": "Exodus", "Exod": "Exodus", "Lev": "Leviticus", "Num": "Numbers",
    "Deut": "Deuteronomy", "Josh": "Joshua", "Judg": "Judges", "Sam": "Samuel", "Kgs": "Kings",
    "Chr": "Chronicles", "Neh": "Nehemiah", "Esth": "Esther", "Ps": "Psalm", "Psa": "Psalm",
    "Prov": "Proverbs", "Eccl": "Ecclesiastes", "Isa": "Isaiah", "Jer": "Jeremiah",
    "Lam": "Lamentations", "Ezek": "Ezekiel", "Dan": "Daniel", "Hos": "Hosea", "Obad": "Obadiah",
    "Mic": "Micah", "Nah": "Nahum", "Hab": "Habakkuk", "Zeph": "Zephaniah", "Hag": "Haggai",
    "Zech": "Zechariah", "Mal": "Malachi", "Matt": "Matthew", "Mt": "Matthew", "Mk": "Mark",
    "Lk": "Luke", "Jn": "John", "Rom": "Romans", "Cor": "Corinthians", "Gal": "Galatians",
    "Eph": "Ephesians", "Phil": "Philippians", "Col": "Colossians", "Thess": "Thessalonians",
    "Tim": "Timothy", "Phlm": "Philemon", "Heb": "Hebrews", "Jas": "James", "Pet": "Peter",
    "Rev": "Revelation",
}
ORDINAL = {"1": "First", "2": "Second", "3": "Third", "I": "First", "II": "Second", "III": "Third"}
ROMAN_REGNAL = {"II": "the Second", "III": "the Third", "IV": "the Fourth", "V": "the Fifth"}

BOOK_RE = "(?:" + "|".join(sorted((re.escape(b) for b in BOOKS), key=len, reverse=True)) + ")"
NUMBERED_BOOKS = {"Samuel", "Kings", "Chronicles", "Corinthians", "Thessalonians", "Timothy", "Peter", "John"}


def verse_phrase(a, b=None):
    return f"verses {a} through {b}" if b else f"verse {a}"


def spell_cv(ch, v1, v2=None, ch2=None):
    """'3', '15' -> 'chapter 3, verse 15'; handles ranges and cross-chapter ranges."""
    if ch2:
        return f"chapter {ch}, verse {v1}, through chapter {ch2}, verse {v2}"
    return f"chapter {ch}, {verse_phrase(v1, v2)}"


# chapter:verse, optional -verse or -chapter:verse
CV = r"(\d+):(\d+)(?:\s*-\s*(\d+)(?::(\d+))?)?"


def _cv_sub(m, offset=0):
    ch, v1, x, y = m.group(1 + offset), m.group(2 + offset), m.group(3 + offset), m.group(4 + offset)
    if y:  # cross-chapter: ch:v1-x:y
        return spell_cv(ch, v1, y, x)
    return spell_cv(ch, v1, x)


def normalize(text):
    t = text
    # Drop URLs, bracketed citation markers like [1] or [a], and dashes normalize to hyphens.
    t = re.sub(r"https?://\S+|www\.\S+", "", t)
    t = re.sub(r"\[[^\]]{0,12}\]", "", t)
    t = t.replace("\u2013", "-").replace("\u2014", ", ")
    # Expand abbreviations of book names ("Isa. 53:5", "1 Cor 15:3").
    t = re.sub(r"\b(" + "|".join(ABBREV) + r")\.?(?=\s+\d)", lambda m: ABBREV[m.group(1)], t)
    # v. / vv. -> verse / verses
    t = re.sub(r"\bvv\.\s*(\d+)\s*-\s*(\d+)", r"verses \1 through \2", t)
    t = re.sub(r"\bvv\.\s*(?=\d)", "verses ", t)
    t = re.sub(r"\bv\.\s*(?=\d)", "verse ", t)
    t = re.sub(r"\bverses (\d+)\s*-\s*(\d+)", r"verses \1 through \2", t)
    # Numbered books: "1 Kings" -> "First Kings", also in prose ("1 Kings opens").
    # John only counts when a chapter follows, and never after "chapter 1" or "verse 2".
    def numbered(m):
        before = t[max(0, m.start() - 9):m.start()].lower()
        if re.search(r"(chapters?|verses?) $", before):
            return m.group(0)
        if m.group(2) == "John" and not re.match(r"\s+\d", t[m.end():]):
            return m.group(0)
        return f"{ORDINAL[m.group(1)]} {m.group(2)}"
    t = re.sub(r"(?<![\w:,])([123]|I{1,3})\s+(" + "|".join(NUMBERED_BOOKS) + r")\b", numbered, t)
    # Regnal numbers: "Shalmaneser III" -> "Shalmaneser the Third"
    t = re.sub(r"\b([A-Z][a-z]+) (II|III|IV)\b", lambda m: f"{m.group(1)} {ROMAN_REGNAL[m.group(2)]}", t)
    # Westminster Standards section numbers: "Confession 8.6" -> "Confession, chapter 8, section 6"
    t = re.sub(r"\b(Confession|Catechism)\s+(\d+)\.(\d+)\b", r"\1, chapter \2, section \3", t)
    # Book chapter:verse references, with following list items ("Isaiah 9:1-2, 6-7" or "; 22:18")
    def book_ref(m):
        book = m.group(1)
        if book in ("Psalm", "Psalms"):  # "Psalm 22, verse 1", not "Psalm, chapter 22"
            return "Psalm " + _cv_sub(m, 1).replace("chapter ", "", 1)
        return f"{book}, " + _cv_sub(m, 1)
    t = re.sub(r"\b(" + BOOK_RE + r")\s+" + CV, book_ref, t)
    # Bare chapter:verse anywhere else, for example "(21:1)" or "and 49:6"
    t = re.sub(r"(?<![\w:])" + CV + r"(?![\w:])", lambda m: _cv_sub(m), t)
    # A list item right after a spelled reference: "verse 15, 21" -> "verse 15, verse 21"
    # Only follows a reference this function spelled out ("chapter N, verse"), never plain prose.
    list_re = re.compile(r"(chapter \d+, (?:verse \d+(?:, verse \d+)*|verses \d+ through \d+)(?:, (?:verse \d+|verses \d+ through \d+))*)"
                         r"(,\s+|,? and\s+)(\d+)(?:\s*-\s*(\d+))?(?![\d:])(?!\s+[A-Z][a-z])(?!\s*(?:years|people|men|days|times|BC|AD))")
    while True:
        t2 = list_re.sub(lambda m: m.group(1) + m.group(2) + verse_phrase(m.group(3), m.group(4)), t)
        if t2 == t:
            break
        t = t2
    # Book plus chapter only: "Isaiah 7 opens" -> "Isaiah, chapter 7 opens";
    # spans "Exodus 7 to 10", "Exodus 7-10", "Kings 10 and 11" -> "chapters".
    def chapter_only(m):
        book, a, joiner, b = m.group(1), m.group(2), m.group(3), m.group(4)
        if book in ("Psalm", "Psalms"):
            return f"Psalm {a}" if not b else f"Psalms {a} {'and' if joiner.strip() == 'and' else 'through'} {b}"
        if b:
            word = "and" if joiner.strip() == "and" else ("to" if joiner.strip() == "to" else "through")
            return f"{book}, chapters {a} {word} {b}"
        return f"{book}, chapter {a}"
    t = re.sub(r"\b(" + BOOK_RE + r")\s+(\d+)(?:(\s*-\s*|\s+to\s+|\s+and\s+)(\d+)(?![\d:]))?\b(?![:\d])",
               chapter_only, t)
    # Remaining numeric ranges like "chapters 6-8"
    t = re.sub(r"\bchapters (\d+)\s*-\s*(\d+)", r"chapters \1 through \2", t)
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r"\(\s*\)", "", t)
    return t.strip()


def spoken_ref(ref):
    return normalize(ref.strip()).rstrip(".") + "."


def ensure_period(s):
    s = s.strip()
    return s if re.search(r"[.!?”\"')]$", s) else s + "."


def load_titles(repo):
    titles = {}
    for f in sorted(glob.glob(os.path.join(repo, "data", "*-graph.json"))):
        for n in json.load(open(f))["nodes"]:
            if n.get("label"):
                titles.setdefault(n["id"], n["label"])
    return titles


def build_script(stop_id, entry, title):
    """Return a list of (text, gap_after_seconds) segments."""
    segs = [(ensure_period(normalize(title)), SECTION_GAP)]
    for p in entry.get("context", []):
        if p and p.strip():
            segs.append((normalize(p), PARA_GAP))
    if len(segs) > 1:
        segs[-1] = (segs[-1][0], SECTION_GAP)
    for passage in entry.get("passages", []):
        if passage.get("ref"):
            segs.append((spoken_ref(passage["ref"]), REF_GAP))
        if passage.get("text"):
            # Scripture is read as written; only references inside it would be touched.
            segs.append((passage["text"].strip(), PARA_GAP))
    if entry.get("passages"):
        segs[-1] = (segs[-1][0], SECTION_GAP)
    for c in entry.get("connections", []):
        if c.get("text"):
            segs.append((normalize(c["text"]), PARA_GAP))
    segs[-1] = (segs[-1][0], 0.5)
    return segs


def script_chars(segs):
    return sum(len(s) for s, _ in segs)


def mp3_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True, check=True)
    return round(float(out.stdout.strip()), 2)


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.expanduser("~/scarlet/Scarlett-thread"))
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--bitrate", default="64k")
    ap.add_argument("--voices", default=",".join(VOICES))
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--dump", action="store_true")
    ap.add_argument("--manifest-only", action="store_true")
    args = ap.parse_args()

    repo = args.repo
    deeper = json.load(open(os.path.join(repo, "data", "deeper.json")))["nodes"]
    titles = load_titles(repo)
    ids = [i for i in deeper if not args.only or i in args.only]
    scripts = {i: build_script(i, deeper[i], titles.get(i, i.replace("_", " "))) for i in ids}

    if args.dump:
        for i in ids:
            print(f"===== {i} ({script_chars(scripts[i])} chars)")
            for s, gap in scripts[i]:
                print(s)
                print(f"   [pause {gap}s]")
        return

    voices = [v for v in args.voices.split(",") if v]
    audio_dir = os.path.join(repo, "audio")

    if not args.manifest_only:
        import numpy as np
        import soundfile as sf
        from kokoro import KPipeline

        pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M", device=args.device)
        total_chars = sum(script_chars(scripts[i]) for i in ids)
        for vkey in voices:
            vname = VOICES[vkey]
            os.makedirs(os.path.join(audio_dir, vkey), exist_ok=True)
            list(pipe("Warm up.", voice=vname, speed=SPEED))
            done_chars, t_start = 0, time.perf_counter()
            for n, i in enumerate(ids, 1):
                out = os.path.join(audio_dir, vkey, f"{i}.mp3")
                chars = script_chars(scripts[i])
                if os.path.exists(out) and os.path.getsize(out) > 0:
                    log(f"[{vkey} {n}/{len(ids)}] skip {i} (exists)")
                    total_chars -= chars
                    continue
                t0 = time.perf_counter()
                parts = []
                for text, gap in scripts[i]:
                    for r in pipe(text, voice=vname, speed=SPEED, split_pattern=r"\n+"):
                        if r.audio is not None:
                            parts.append(r.audio.numpy())
                    if gap:
                        parts.append(np.zeros(int(gap * SAMPLE_RATE), dtype=np.float32))
                audio = np.concatenate(parts)
                wav = out + ".tmp.wav"
                tmp = out + ".tmp.mp3"
                sf.write(wav, audio, SAMPLE_RATE)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1",
                                "-codec:a", "libmp3lame", "-b:a", args.bitrate, tmp], check=True)
                os.remove(wav)
                os.replace(tmp, out)  # atomic, so an interrupted run never leaves a partial file
                done_chars += chars
                el = time.perf_counter() - t_start
                eta = el / done_chars * (total_chars - done_chars) if done_chars else 0
                log(f"[{vkey} {n}/{len(ids)}] {i}: {chars} chars, {len(audio)/SAMPLE_RATE:.1f}s audio, "
                    f"{time.perf_counter()-t0:.1f}s render, ETA this voice {eta/60:.1f} min")

    # Manifest from what is on disk, so it is always accurate.
    manifest = {"voices": {k: VOICES[k] for k in VOICES}, "bitrate": args.bitrate, "speed": SPEED,
                "model": "Kokoro-82M", "stops": {}}
    for i in deeper:
        row = {}
        for vkey in VOICES:
            p = os.path.join(audio_dir, vkey, f"{i}.mp3")
            if os.path.exists(p) and os.path.getsize(p) > 0:
                row[vkey] = mp3_duration(p)
        if row:
            manifest["stops"][i] = row
    os.makedirs(audio_dir, exist_ok=True)
    with open(os.path.join(audio_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    log(f"manifest written: {len(manifest['stops'])} stops")


if __name__ == "__main__":
    main()
