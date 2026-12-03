---
name: translate
description: Translate and localize Aaptaha (the Discord bot) with its gettext files in this translations repo (which the bot's repo includes as `Anuvaada`). Use this whenever user-facing bot text is added or changed, when wrapping strings with `_()` / `anuvaadak`, when making or updating .pot/.po files, when translating to Hindi or to any other Indian language (Gujarati, Kannada, Bengali, Telugu, ...), when reviewing translation style (everyday register, word choice, nasal spellings, placeholders), or when checking that a change didn't alter any message users see. Use it even for small requests like "add hindi for this", "translate the new command", or "add Marathi".
---

# Translating Aaptaha

English is the canonical text. Hindi is translated from it with care, and
reviewed by the maintainer, in an everyday register that prefers the
language's own words over loanwords and over bookish coinages. Any other
Indian language (Gujarati, Kannada, Bengali, Telugu, ...) is translated
from the Hindi, to carry that style over, with its meaning checked against
the English. The style is the maintainer's choice for every Indian language,
southern ones included, and its rules are in `references/style.md`.

## The two repos

This skill lives in the translations repo (public), which has every
translation file. The bot's code is in a separate repo, `aaptaha/seva`, which
includes this repo as the `Anuvaada` symlink, so `Anuvaada/` in the bot's
repo is this repo's root.

Most of this skill needs the bot's repo: the templates are made from its
code, `po.py` runs from its root, and changing text in the code happens
there. Its root has `Anuvaada/` and `Cogs/` in it; if you don't know where
it is, ask the maintainer. Without it, only translating the existing .po
files is possible: follow `references/style.md`, and tell the maintainer
that the templates couldn't be checked against the code.

## How it fits together

- **In the code**, `_ = anuvaadak(source=__file__, ctx=ctx)` gives the
  translator for the language of the command (`Factory/translator.py`; the
  language comes from `Factory/hindi.py`). Owner-only code and code without a
  user (logs, the guild-join greeting, board posts) isn't translated.
- **Files** live in this repo (`Anuvaada/` from the bot's repo), mirroring
  the bot's folders:
  `0_pot/<path>/<name>.pot`, `en_IN/<path>/<name>_en_IN.po`,
  `hi_IN/<path>/<name>_hi_IN.po`, one folder per language. The path follows
  the source: `Cogs/…`, `Factory/…`, `Aaptaha/…`, except that `Aaptaha/Events/…`
  becomes `Events/…`, and files with `cog_root=True` go in a `Cog/` folder.
- **`0_generated/`** is what the bot reads. `compile.sh` builds it, and its
  README says not to edit it by hand. Each .pot also has a copy there.
- **Fallback:** a string missing in a language comes from the English .po,
  and from the msgid if English lacks it too.
- **Commits:** this repo needs GPG-signed commits, so leave its changes for
  the maintainer to commit.
- **New languages:** the bot only picks `en_IN` or `hi_IN` today. Using another
  language needs code changes (language detection, slash commands, aliases);
  ask the maintainer before doing that. Its files can be made beforehand.

## Writing translatable text in the code

- Wrap every message users see: `_("…")`, with named placeholders filled by
  `.format()` (an f-string inside `_()` can't be translated).
- **Long messages get a short key** as the msgid, and the full English goes
  in the `en_IN` .po. The msgid is the lookup key for every language, so
  rewording it in the code orphans every translation of it, while rewording
  the English .po changes nothing else. A key must have the same placeholders
  as its full text, or `msgfmt -c` rejects the file. Existing examples:
  `"Pick the anyboard channel, in 20s."`, `"Not everyone agreed, {author}."`.
- **Changing an existing msgid** loses its translations unless it is renamed
  in every .po first (`po.py rename`, below).
- **Don't let code depend on translated text.** Don't search a translated
  string for markers (keep the parts in separate variables instead), and when
  comparing with a message sent earlier, build both with the same function.
  Keep translated button labels in variables if the code checks them later.
- Changes to code should not change what users see unless that's the intent;
  `po.py compare` shows it.

## Workflow

Run from the bot's repo root, with the system `python3` (it has babel; the
bot's venv doesn't). Keep the JSON files below in a scratch
folder, not in either repo.

```bash
P=Anuvaada/.agents/skills/translate/scripts/po.py

python3 $P status [-v] [src.py ...]   # what's missing, per file and language

# If a msgid changes (like a long one becoming a short key), rename it in
# every .po *first*; otherwise syncing treats it as gone and drops its
# translations.
python3 $P rename src.py "old msgid" "new msgid"

python3 $P pot src.py ...                          # template from the code
python3 $P en src.py ... --keys keys.json          # English .po
python3 $P translate hi_IN src.py ... --strings hi.json   # any language
python3 $P poedit Anuvaada/<lang>/<path>.po ...    # save the changed .po
bash Anuvaada/compile.sh                           # rebuild 0_generated

python3 $P check                                   # see below
python3 $P compare --keys keys.json                # vs HEAD of both repos
```

- `keys.json` maps each short key to its full English:
  `{"Pick the anyboard channel, in 20s.": "Pick the channel where …"}`.
  Other msgids get themselves as their English.
- The strings file maps each msgid to its translation, or to
  `{"text": "…", "unsure": "why"}`, which adds a `# unsure: …` comment for
  the maintainer to review. Entries without a translation stay empty (and
  fall back to English).
- `check` runs `msgfmt -c` on every .po, makes sure each translation has the
  same placeholders as the English, and flags anusvara used for a nasal
  letter (in every Indic script). It also counts the entries marked unsure.
- `compare` checks every message the code sends, in every language, against
  the committed version (`--rev` for the bot, `--tr-rev` for the
  translations repo), pairing short keys with the msgids they replaced.

## Keeping the files tidy

The maintainer reads every diff, so a .po or .pot changes only where its
content does:

- **No wrapping.** These aren't code: write each string on one line, split
  only after `\n`, however long it is. Lines that are already wrapped stay
  as they are.
- **The header stays as it is,** with the order of its lines and
  `charset=UTF-8`. Only `POT-Creation-Date`, `PO-Revision-Date`,
  `Last-Translator` and `X-Generator` change, and a changed one is written
  on one line. The README's "Translation files" section has the rules for
  its fields.
- **An entry whose text didn't change keeps its lines;** only its `#:`
  references and flags follow the .pot.
- **New .po files** get the header Poedit makes when it creates a
  translation from the .pot.

`po.py` follows these rules: it edits the files as text, so don't rewrite
them with other tools (`msgmerge`, `msgcat`, babel's `write_po`), which
rewrap lines and reorder the header (gettext 1.0 even turns `UTF-8` into
`ASCII`). An unchanged .pot keeps its date.

**Poedit** (the system `/usr/bin/poedit`, 3.10) is the maintainer's editor,
and saving a .po with it sets `PO-Revision-Date`, `X-Generator`, and
`Last-Translator` from its preferences. `po.py poedit` does that for every
.po you changed: it runs Poedit in a nested X server (Xephyr, driven with
xdotool), keeps only those header lines from what Poedit writes (it
reformats some older files), and deletes the `.mo` it makes. If Poedit is
already running, it stops: ask the maintainer to quit Poedit, since a new
`poedit` would hand its file to the running one, and Poedit saves changed
preferences only when it quits.

## Translating

Read `references/style.md` before writing any translation; it has the rules
for every Indian language and the Hindi glossary. Work from full texts, not
msgids (a msgid may be a short key): the full English is in the `en_IN` .po.
Keep placeholders, markdown, backticks and line breaks.

**Hindi** is the maintainer's language: follow the style guide closely and
show them what you wrote.

**Other languages:** translate from the Hindi entry, which carries the
intended style (word choice, register, cultural adaptations), and check its
meaning against the full English, which is canonical:

- When the two disagree, the English wins, unless the Hindi difference is a
  deliberate adaptation (like a joke made Indian); then adapt it the same way
  for the target language, or ask.
- Don't carry over what is specific to Hindi: command names like
  `/आ विन्यास` become the language's own (or the English ones).
- If an entry has no Hindi yet, translate the English in the same style.
- Add the language's spellings and glossary to `references/style.md` as you
  settle them, so later translations stay consistent.

If the maintainer can't review the language you're translating:

- Mark any entry you aren't confident about as `unsure`, with the reason
  (an uncertain word, a register you're unsure of, a script convention).
  Being honest here is the point: the maintainer relies on these marks to get
  the right entries checked.
- In the report, say plainly that the translation is unreviewed, how many
  entries are marked unsure, and why.

## Before finishing

- `status` shows nothing missing for the files you touched.
- `check` passes (it exits with an error otherwise).
- `compare` shows only the changes you intended.
- `git diff` of the translations repo shows only intended changes too (see
  "Keeping the files tidy").
- For code changes: the cogs still load, and flake8 is clean.
- Tell the maintainer what's waiting to be committed in each repo.
