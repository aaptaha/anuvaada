#!/usr/bin/env python3
"""
Translation file helper for Aaptaha. It lives in the translations repo, but
reads the bot's code, so run it from the bot's repo root (which has this
repo as Anuvaada/), like:

    python3 Anuvaada/.agents/skills/translate/scripts/po.py status

Use the system python3 (it needs babel, which the bot's venv doesn't have),
with msgfmt installed, and Poedit, Xephyr and xdotool for `poedit`.

    po.py status [source.py ...] [-v]        Gaps between code and files
    po.py pot source.py ...                  Make the .pot from the code
    po.py en source.py ... [--keys K.json]   Make/sync the English .po
    po.py rename source.py OLD NEW           Rename a msgid in every .po
    po.py translate LANG source.py ... --strings S.json
                                             Make/sync a translation .po
    po.py poedit file.po ...                 Save files with Poedit
    po.py check [source.py ...]              Lint translations, msgfmt -c
    po.py compare [--rev R] [--tr-rev R] [--keys K]
                                             Did any message users see change?

K.json maps a short key (msgid) to its full English text. S.json maps a
msgid to its translation, or to {"text": ..., "unsure": "why"} to mark it
for review. After changing .po files, run `bash Anuvaada/compile.sh`.

The files are edited as text, so that only what changes in them does: the
header keeps its lines, and nothing is wrapped (a string is split only after
its newlines, like Poedit writes it).
"""
import argparse
import datetime
import gettext
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

from babel import Locale
from babel.messages.catalog import Catalog
from babel.messages.extract import extract_from_file
from babel.messages.pofile import read_po

A = "Anuvaada"
TOP_DIRS = ("/Cogs/", "/Events/", "/Factory/", "/Aaptaha/")
NOW = datetime.datetime.now(
    datetime.timezone(datetime.timedelta(hours=5, minutes=30))
).strftime("%Y-%m-%d %H:%M+0530")

HEADER = """\
# Translations template for Aaptaha.
# Copyright (C) 2026 Gouenji Shuuya
# This file is distributed under the same license as the Aaptaha project.
# Gouenji Shuuya <65014251+gouenji-shuuya@users.noreply.github.com>, 2026.
#
{fuzzy}msgid ""
msgstr ""
"Project-Id-Version: Aaptaha Translations\\n"
"Report-Msgid-Bugs-To: https://github.com/aaptaha/aaptaha-translations\\n"
"POT-Creation-Date: {pot_date}\\n"
{rest}"""

POT_REST = """\
"PO-Revision-Date: YEAR-MO-DA HO:MI+ZONE\\n"
"Last-Translator: FULL NAME <EMAIL@ADDRESS>\\n"
"Language-Team: LANGUAGE <LL@li.org>\\n"
"MIME-Version: 1.0\\n"
"Content-Type: text/plain; charset=utf-8\\n"
"Content-Transfer-Encoding: 8bit\\n"
"Generated-By: Babel 2.18.0\\n"
"""

# Unicode blocks of the Indic scripts with an anusvara. They share a layout:
# anusvara at +0x02, stops and nasals (ka to ma) at +0x15 to +0x2E, all
# consonants at +0x15 to +0x39, and the vowel signs aa, i, u, uu at +0x3E,
# +0x3F, +0x41, +0x42 (signs above the letter, like e and o, mark a nasal
# vowel, not a nasal consonant).
INDIC_BLOCKS = (0x0900, 0x0980, 0x0A00, 0x0A80, 0x0B00, 0x0C00, 0x0C80,
                0x0D00)


def nasal_rule(base):
    """Anusvara standing for a nasal consonant before a stop or nasal."""
    c = lambda offset: chr(base + offset)  # noqa: E731
    return re.compile(f"(?:[{c(0x15)}-{c(0x39)}]|[{c(0x3E)}{c(0x3F)}"
                      f"{c(0x41)}{c(0x42)}]){c(0x02)}[{c(0x15)}-{c(0x2E)}]")


NASAL_RULES = [nasal_rule(base) for base in INDIC_BLOCKS]


###############################################################################
# Where things are


def languages():
    """The language folders in the translations repo, like hi_IN."""
    return sorted(d for d in os.listdir(A)
                  if not d.startswith(("0_", "."))
                  and os.path.isdir(f"{A}/{d}"))


def location(source):
    """(folder, name) of the files, the same way Factory/translator.py does."""
    path = "/" + source
    top = next((t for t in TOP_DIRS if t in path), "/Root/")
    rest = os.path.basename(source) if top == "/Root/" else path.split(top)[1]
    folder = (top.strip("/") + "/" + os.path.dirname(rest)).rstrip("/")
    with open(source, encoding="utf-8") as f:
        if "cog_root=True" in f.read() and top == "/Cogs/":
            folder += "/Cog"
    return folder, os.path.basename(rest)[:-3]


def pot_path(source):
    folder, name = location(source)
    return f"{A}/0_pot/{folder}/{name}.pot"


def po_path(source, lang):
    folder, name = location(source)
    return f"{A}/{lang}/{folder}/{name}_{lang}.po"


def translated_sources():
    """All sources in the bot which use the translator."""
    files = subprocess.run(["git", "ls-files", "*.py"], capture_output=True,
                           text=True, check=True).stdout.split()
    return [f for f in files if f != "Factory/translator.py"
            and "anuvaadak(" in open(f, encoding="utf-8").read()]


def code_msgids(source):
    """(line, msgid, comments, context) for each msgid in the code."""
    return list(extract_from_file("python", source, keywords={"_": None},
                                  comment_tags=("TRANSLATORS:",)))


def load(path):
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return read_po(f)


###############################################################################
# Editing the files as text


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def escape(text):
    return (text.replace("\\", "\\\\").replace('"', '\\"')
            .replace("\n", "\\n").replace("\t", "\\t"))


def unquote(lines):
    """The string in msgid/msgstr lines (obsolete #~ ones too)."""
    text = "".join(re.match(r'(?:#~ ?)?(?:\w+(?:\[\d+\])? )?"(.*)"$',
                            line).group(1) for line in lines)
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(
        m.group(1), m.group(1)), text)


def quote(keyword, text):
    """msgid/msgstr lines: one line, or split after each newline."""
    if "\n" not in text[:-1]:
        return [f'{keyword} "{escape(text)}"']
    parts = re.findall(r"[^\n]*\n|[^\n]+$", text)
    return [f'{keyword} ""'] + [f'"{escape(part)}"' for part in parts]


def refs_line(refs):
    refs = list(refs)
    return ["#: " + " ".join(refs)] if refs else []


def flags_line(flags):
    return ["#, " + ", ".join(flags)] if flags else []


class Entry:
    """An entry of a .po/.pot, which keeps its lines until it changes."""

    def __init__(self, lines):
        self.lines = list(lines)
        self.obsolete = any(line.startswith("#~") for line in lines)
        self.comments, self.auto, self.refs, self.flags = [], [], [], []
        self.previous, self.ids, self.msgstr = [], [], []
        part = None
        for line in [] if self.obsolete else lines:
            if line.startswith("#."):
                self.auto.append(line)
            elif line.startswith("#:"):
                self.refs.append(line)
            elif line.startswith("#,"):
                self.flags.append(line)
            elif line.startswith("#|"):
                self.previous.append(line)
            elif line.startswith("#"):
                self.comments.append(line)
            else:
                if line.startswith("msgstr"):
                    part = self.msgstr
                elif not line.startswith('"'):
                    part = self.ids  # msgctxt, msgid, msgid_plural
                part.append(line)
        self.original = self.parts()

    def parts(self):
        return tuple(tuple(p) for p in (
            self.comments, self.auto, self.refs, self.flags, self.previous,
            self.ids, self.msgstr))

    def render(self):
        if self.obsolete or self.parts() == self.original:
            return self.lines
        return [line for part in self.parts() for line in part]

    @property
    def key(self):
        """(msgctxt, msgid)"""
        ctxt, msgid, part = [], [], None
        for line in self.ids:
            if line.startswith("msgctxt"):
                part = ctxt
            elif line.startswith("msgid_plural"):
                part = None
            elif line.startswith("msgid"):
                part = msgid
            if part is not None:
                part.append(line)
        return (unquote(ctxt) if ctxt else None), unquote(msgid)

    @property
    def msgid(self):
        return self.key[1]

    @property
    def text(self):
        return unquote(self.msgstr)

    def ref_list(self):
        return [ref for line in self.refs for ref in line[2:].split()]

    def flag_list(self):
        return [f.strip() for line in self.flags
                for f in line[2:].split(",") if f.strip()]

    def follow(self, template):
        """Take the references, flags and comments of the .pot's entry."""
        if self.ref_list() != template.ref_list():
            self.refs = refs_line(template.ref_list())
        flags = ([f for f in self.flag_list() if f == "fuzzy"]
                 + [f for f in template.flag_list() if f != "fuzzy"])
        if set(flags) != set(self.flag_list()):
            self.flags = flags_line(flags)
        if self.auto != template.auto:
            self.auto = list(template.auto)

    def obsoleted(self):
        """The entry as msgmerge keeps one that the code no longer has."""
        return Entry(self.comments
                     + ["#~ " + line for line in self.ids + self.msgstr])


def parse(text):
    """(header lines, entries, ending) of a .po/.pot."""
    blocks = [b.split("\n") for b in re.split(r"\n[ \t]*\n+",
                                              text.strip("\n")) if b.strip()]
    header = blocks.pop(0) if blocks and 'msgid ""' in blocks[0] else []
    ending = "\n\n" if text.endswith("\n\n") else "\n"
    return header, [Entry(b) for b in blocks], ending


def write(path, header, entries, ending):
    blocks = ([header] if header else []) + [e.render() for e in entries]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n\n".join("\n".join(b) for b in blocks) + ending)


def header_fields(header):
    """{field: (first line, last line)} of a header."""
    fields, start, name = {}, None, None
    for i in range(header.index('msgstr ""') + 1, len(header)):
        if start is None:
            start = i
            match = re.match(r'"([^:"]+): ', header[i])
            name = match.group(1) if match else None
        if header[i].endswith('\\n"') or i == len(header) - 1:
            if name:
                fields[name] = (start, i)
            start = None
    return fields


def header_value(header, field):
    span = header_fields(header).get(field)
    if span is None:
        return None
    text = unquote(header[span[0]:span[1] + 1])
    return text.split(": ", 1)[1].rstrip("\n") if ": " in text else ""


def set_header(header, field, value):
    """The header with a field set; a changed field gets one line."""
    if header_value(header, field) == value:
        return header
    line = [f'"{field}: {escape(value)}\\n"']
    span = header_fields(header).get(field)
    if span is None:
        return header + line
    return header[:span[0]] + line + header[span[1] + 1:]


def poedit_translator():
    """Last-Translator the way Poedit fills it, from its preferences."""
    try:
        config = read(os.path.expanduser("~/.config/poedit/config"))
    except OSError:
        return ""
    prefs = dict(re.findall(r"^(translator_name|translator_email)=(.*)$",
                            config, re.M))
    name = prefs.get("translator_name", "").strip()
    email = prefs.get("translator_email", "").strip()
    return f"{name} <{email}>" if name and email else name


def new_po_header(pot_header, lang):
    """The header Poedit's "Create new translation" makes from a .pot."""
    header = set_header(pot_header, "PO-Revision-Date", NOW)
    header = set_header(header, "Last-Translator", poedit_translator())
    header = set_header(header, "Language-Team",
                        Locale.parse(lang).get_language_name("en"))
    header = set_header(header, "Content-Type", "text/plain; charset=UTF-8")
    if header_value(header, "Language") is None:
        end = header_fields(header)["Language-Team"][1] + 1
        header = header[:end] + [f'"Language: {lang}\\n"'] + header[end:]
    return header


def split_string(value):
    """(text, note) from a strings file value."""
    if value is None or isinstance(value, str):
        return value, None
    return value["text"], value.get("unsure")


def fill(entry, lookup, missing):
    """Translate an empty entry with lookup(msgid)."""
    if entry.text:
        return
    text, note = split_string(lookup(entry.msgid))
    if text is None:
        missing.append(entry.msgid)
        return
    entry.msgstr = quote("msgstr", text)
    if note:
        entry.comments = [f"# unsure: {note}"] + entry.comments


def make_po(source, lang, lookup):
    """
    Make or sync a .po from the .pot, filling empty entries with
    lookup(msgid), which gives a string, {"text", "unsure"}, or None.
    Returns the path, and the msgids still without a translation.
    """
    pot, po = pot_path(source), po_path(source, lang)
    pot_header, template, _ = parse(read(pot))
    missing, entries = [], []

    if not os.path.exists(po):
        header, ending = new_po_header(pot_header, lang), "\n"
        for t in template:
            entries.append(Entry(t.lines))
            fill(entries[-1], lookup, missing)
        write(po, header, entries, ending)
        return po, missing

    # Bring it up to date with the .pot like msgmerge, without guessing
    # translations, and keeping the lines of what doesn't change
    header, old, ending = parse(read(po))
    header = set_header(header, "POT-Creation-Date",
                        header_value(pot_header, "POT-Creation-Date"))
    live = {e.key: e for e in old if not e.obsolete}
    for t in template:
        entry = live.pop(t.key, None)
        if entry is None:
            entry = Entry(t.lines)
        else:
            entry.follow(t)
        fill(entry, lookup, missing)
        entries.append(entry)
    entries += [e for e in old if e.obsolete]
    entries += [e.obsoleted() for e in live.values() if e.text]
    write(po, header, entries, ending)
    return po, missing


###############################################################################
# Commands


def cmd_status(args):
    clean = True
    for source in args.sources or translated_sources():
        ids = list(dict.fromkeys(m[1] for m in code_msgids(source)))
        report = []
        files = [("pot", pot_path(source))]
        files += [(lang, po_path(source, lang)) for lang in languages()]
        for kind, path in files:
            catalog = load(path)
            if catalog is None:
                report.append((kind, "no file", ids))
                continue
            gaps = [i for i in ids if catalog.get(i) is None
                    or (kind != "pot" and (not catalog.get(i).string
                                           or catalog.get(i).fuzzy))]
            if gaps:
                report.append((kind, f"{len(gaps)} missing", gaps))
        if report:
            clean = False
            print(f"{source}: " + ", ".join(f"{k} {s}" for k, s, _ in report))
            if args.verbose:
                for kind, _status, gaps in report:
                    for msgid in gaps:
                        print(f"    {kind}: {msgid!r}")
    if clean:
        print("Every file is complete.")


def cmd_pot(args):
    for source in args.sources:
        pot = pot_path(source)
        catalog = Catalog()
        for line, msg, comments, _ in code_msgids(source):
            catalog.add(msg, locations=[(os.path.basename(source), line)],
                        auto_comments=comments)
        entries = [Entry([f"#. {c}" for c in m.auto_comments]
                         + refs_line(f"{f}:{n}" for f, n in m.locations)
                         + flags_line(sorted(m.flags))
                         + quote("msgid", m.id) + ['msgstr ""'])
                   for m in catalog if m.id]

        if os.path.exists(pot):
            # Keep its header, with a new date, and the lines of its entries
            header, old, ending = parse(read(pot))
            before = [e.render() for e in old]
            old = {e.key: e for e in old if not e.obsolete}
            for i, entry in enumerate(entries):
                if entry.key in old:
                    old[entry.key].follow(entry)
                    entries[i] = old[entry.key]
            if [e.render() for e in entries] == before:
                print("pot", pot, "unchanged")
                continue
            header = set_header(header, "POT-Creation-Date", NOW)
        else:
            header = HEADER.format(fuzzy="#, fuzzy\n", pot_date=NOW,
                                   rest=POT_REST).rstrip("\n").split("\n")
            ending = "\n\n"  # Like babel writes them

        # Write it, and its copy in 0_generated (every .pot has one there)
        for path in (pot, pot.replace("/0_pot/", "/0_generated/")):
            write(path, header, entries, ending)
        print("pot", pot, len(entries), "msgids")


def cmd_en(args):
    keys = json.load(open(args.keys, encoding="utf-8")) if args.keys else {}
    for source in args.sources:
        # The English is the msgid itself, unless it's a short key
        po, _ = make_po(source, "en_IN", lambda i: keys.get(i, i))
        print("en_IN", po)


def cmd_translate(args):
    strings = json.load(open(args.strings, encoding="utf-8"))
    for source in args.sources:
        po, missing = make_po(source, args.lang, strings.get)
        print(args.lang, po, f"({len(missing)} still untranslated)")
        for msgid in missing:
            print("    ", repr(msgid))


def cmd_rename(args):
    renamed = []
    for lang in languages():
        po = po_path(args.source, lang)
        if not os.path.exists(po):
            continue
        header, entries, ending = parse(read(po))
        for entry in entries:
            if not entry.obsolete and entry.key == (None, args.old):
                entry.ids = quote("msgid", args.new)
                # The format flag belongs to the old msgid; syncing adds it
                # back from the .pot if the new one needs it.
                if "{" not in args.new:
                    entry.flags = flags_line(
                        [f for f in entry.flag_list()
                         if f != "python-brace-format"])
                write(po, header, entries, ending)
                renamed.append(po)
                break
    if not renamed:
        sys.exit(f"{args.old!r} isn't in any .po of {args.source}")
    print("renamed in", ", ".join(renamed))


def placeholders(text):
    return set(re.findall(r"\{[^{}]*\}", text))


def cmd_check(args):
    problems = unsure = 0
    for source in args.sources or translated_sources():
        en = load(po_path(source, "en_IN"))
        for lang in languages():
            path = po_path(source, lang)
            catalog = load(path)
            if catalog is None:
                continue
            result = subprocess.run(["msgfmt", "-c", "-o", os.devnull, path],
                                    capture_output=True, text=True)
            if result.returncode:
                problems += 1
                print(result.stderr.strip())
            if lang == "en_IN":
                continue
            for m in catalog:
                if not m.id or not m.string:
                    continue
                unsure += any(c.startswith("unsure:")
                              for c in m.user_comments)
                english = en.get(m.id).string if en and en.get(m.id) else m.id
                where = f"{lang} {source}: {m.id[:50]!r}"
                if placeholders(m.string) != placeholders(english):
                    problems += 1
                    print(f"{where}: placeholders "
                          f"{sorted(placeholders(m.string))}, English has "
                          f"{sorted(placeholders(english))}")
                for word in re.findall(r"\S+", m.string):
                    if any(rule.search(word) for rule in NASAL_RULES):
                        problems += 1
                        print(f"{where}: anusvara for a nasal letter in "
                              f"{word}")
    print(f"{problems} problems, {unsure} translations marked unsure")
    sys.exit(1 if problems else 0)


def cmd_compare(args):
    """Compare every message in every language with the one at REV."""
    keys = json.load(open(args.keys, encoding="utf-8")) if args.keys else {}
    old_gen = tempfile.mkdtemp()
    archive = subprocess.run(["git", "-C", A, "archive", args.tr_rev,
                              "0_generated"], capture_output=True, check=True)
    tarfile.open(fileobj=io.BytesIO(archive.stdout)).extractall(old_gen)

    def translator(base, source, lang):
        """Like Factory/translator.py, falling back to English."""
        folder, name = location(source)
        localedir = f"{base}/0_generated/{folder}"
        t = gettext.translation(f"{name}_{lang}", localedir, [lang],
                                fallback=True)
        if lang != "en_IN":
            t.add_fallback(gettext.translation(f"{name}_en_IN", localedir,
                                               ["en_IN"], fallback=True))
        return t.gettext

    changed = same = 0
    for source in translated_sources():
        old_src = subprocess.run(["git", "show", f"{args.rev}:{source}"],
                                 capture_output=True, text=True)
        old_ids = set()
        if old_src.returncode == 0:
            with tempfile.NamedTemporaryFile("w", suffix=".py",
                                             delete=False) as f:
                f.write(old_src.stdout)
            old_ids = {m[1] for m in code_msgids(f.name)}
        new_ids = {m[1] for m in code_msgids(source)}

        # Same msgids, and short keys which replaced an old msgid
        pairs = [(i, i) for i in old_ids & new_ids]
        pairs += [(keys[k], k) for k in new_ids - old_ids
                  if k in keys and keys[k] in old_ids]
        for lang in languages():
            before = translator(old_gen, source, lang)
            after = translator(A, source, lang)
            for old, new in pairs:
                if before(old) == after(new):
                    same += 1
                else:
                    changed += 1
                    print(f"{lang} {source}: {new!r}\n   {before(old)!r}\n"
                          f"-> {after(new)!r}")
        for msgid in sorted(old_ids - new_ids - set(keys.values())):
            print(f"no longer in {source}: {msgid!r}")
    print(f"{same} the same, {changed} changed")


def wait_for(condition, seconds):
    """Poll condition() until it's true; its value, or None on timeout."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        value = condition()
        if value:
            return value
        time.sleep(0.2)
    return None


def poedit_save(path, env):
    """Save a .po with Poedit, keeping only its header stamps."""
    before, mtime = read(path), os.stat(path).st_mtime_ns
    mo = path[:-3] + ".mo"
    had_mo = os.path.exists(mo)

    def xdotool(*args):
        return subprocess.run(["xdotool", *args], env=env, text=True,
                              capture_output=True).stdout.split()

    app = subprocess.Popen(["poedit", path], env=env,
                           stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
    try:
        title = "^" + re.escape(os.path.basename(path)) + "( |$)"
        window = wait_for(lambda: xdotool("search", "--name", title), 20)
        if not window:
            return False
        time.sleep(0.5)
        for _ in range(3):
            xdotool("windowfocus", "--sync", window[0])
            xdotool("key", "--clearmodifiers", "ctrl+s")
            if wait_for(lambda: os.stat(path).st_mtime_ns != mtime, 5):
                break
        else:
            return False
        time.sleep(0.5)  # Let it finish writing, and make the .mo
    finally:
        app.terminate()
        app.wait()

    # Poedit reformats some files as it saves them (it rewraps lines and
    # reorders the header), so keep the file as it was, with Poedit's stamps
    stamps = parse(read(path))[0]
    head, sep, rest = before.partition("\n\n")
    header = head.split("\n")
    for field in ("PO-Revision-Date", "Last-Translator", "X-Generator"):
        value = header_value(stamps, field)
        if value is not None:
            header = set_header(header, field, value)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(header) + sep + rest)
    if not had_mo and os.path.exists(mo):
        os.remove(mo)
    return True


def cmd_poedit(args):
    """
    Save .po files with Poedit, which sets PO-Revision-Date, X-Generator,
    and Last-Translator from its preferences. It runs in a nested X server
    (Xephyr), where xdotool can press its keys.
    """
    for tool in ("poedit", "Xephyr", "xdotool"):
        if not shutil.which(tool):
            sys.exit(f"{tool} isn't installed.")
    if any(not f.endswith(".po") for f in args.files):
        sys.exit("Only .po files can be saved with Poedit.")
    if subprocess.run(["pgrep", "-x", "poedit|poeditor"],
                      capture_output=True).returncode == 0:
        sys.exit("Poedit is running: ask the maintainer to quit it. A new "
                 "poedit would hand its file to the running one, and Poedit "
                 "saves changed preferences only when it quits.")

    number = next(n for n in range(90, 100)
                  if not os.path.exists(f"/tmp/.X11-unix/X{n}")
                  and not os.path.exists(f"/tmp/.X{n}-lock"))
    xephyr = subprocess.Popen(["Xephyr", f":{number}", "-noreset", "-ac",
                               "-screen", "1280x800",
                               "-title", "po.py poedit"],
                              stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL)
    env = dict(os.environ, DISPLAY=f":{number}", GDK_BACKEND="x11")
    failed = 0
    try:
        if not wait_for(lambda: os.path.exists(f"/tmp/.X11-unix/X{number}"),
                        10):
            sys.exit("Xephyr didn't start.")
        for path in args.files:
            saved = poedit_save(os.path.abspath(path), env)
            failed += not saved
            print("saved" if saved else "NOT SAVED", path)
    finally:
        xephyr.terminate()
        xephyr.wait()
    sys.exit(1 if failed else 0)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("status")
    p.add_argument("sources", nargs="*")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("pot")
    p.add_argument("sources", nargs="+")
    p.set_defaults(func=cmd_pot)

    p = sub.add_parser("en")
    p.add_argument("sources", nargs="+")
    p.add_argument("--keys")
    p.set_defaults(func=cmd_en)

    p = sub.add_parser("rename")
    p.add_argument("source")
    p.add_argument("old")
    p.add_argument("new")
    p.set_defaults(func=cmd_rename)

    p = sub.add_parser("translate")
    p.add_argument("lang")
    p.add_argument("sources", nargs="+")
    p.add_argument("--strings", required=True)
    p.set_defaults(func=cmd_translate)

    p = sub.add_parser("poedit")
    p.add_argument("files", nargs="+")
    p.set_defaults(func=cmd_poedit)

    p = sub.add_parser("check")
    p.add_argument("sources", nargs="*")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("compare")
    p.add_argument("--rev", default="HEAD", help="bot repo revision")
    p.add_argument("--tr-rev", default="HEAD",
                   help="translations repo revision")
    p.add_argument("--keys")
    p.set_defaults(func=cmd_compare)

    args = parser.parse_args()

    # The paths are relative to the bot's repo root
    if args.command != "poedit" and not (os.path.isdir(A)
                                         and os.path.isdir("Cogs")):
        sys.exit("Run this from the bot's repo root, which has the "
                 "translations repo as Anuvaada/.")

    args.func(args)


if __name__ == "__main__":
    main()
