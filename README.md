# SmartSort 🗂️

**English** | [Türkçe](README.tr.md)

A small command-line tool that tidies messy folders (like Downloads). It sorts files into category folders using simple rules, and can optionally ask an AI model (Claude) about files the rules can't place. Everything is safe by default: it shows a plan first, never overwrites files, and can undo its last run. The tool speaks English and Turkish.

## Why I built this

I'm an Artificial Intelligence Engineering student, and my own Downloads folder is a mess. I wanted a practical first project where I could combine plain Python automation with an LLM in a way that is useful and easy to trust. The AI is only a fallback for unclear files, and the tool works fully offline without it.

## Features

- **Dry run by default**: shows what would move; nothing changes until you pass `--apply`
- **Rule-based sorting** by file extension (Images, Documents, Spreadsheets, Code, Archives, Audio, Video, Installers)
- **Optional AI fallback** (`--ai`): for files with unknown extensions, Claude picks one of the existing categories from the file name and a short text preview
- **Undo**: every run writes a log, so `smartsort undo` puts files back
- **No overwrites**: name clashes become `report_1.pdf`, `report_2.pdf`, ...
- **Bilingual**: English and Turkish messages (`--lang en` / `--lang tr`)
- **Tested**: 12 pytest tests, run automatically with GitHub Actions

## Install

Requires Python 3.10 or newer.

```bash
git clone https://github.com/Merttuncel1/ai-otomasyon.git
cd ai-otomasyon
pip install -e .            # rules only, works offline
pip install -e ".[ai]"      # also installs the optional AI support
```

## Usage

```bash
# 1. Preview (nothing is moved)
smartsort organize ~/Downloads

# 2. Actually move the files
smartsort organize ~/Downloads --apply

# 3. Changed your mind? Undo the last run
smartsort undo ~/Downloads

# Turkish output
smartsort --lang tr organize ~/Downloads
```

Example output:

```text
Plan for Downloads (6 file(s)):
  budget.xlsx  ->  Spreadsheets/
  cv.pdf  ->  Documents/
  holiday.jpg  ->  Images/
  notes.xyz  ->  Other/
  script.py  ->  Code/
  setup.exe  ->  Installers/
Dry run only. Nothing was moved. Re-run with --apply to move the files.
```

You can also set the language once with the `SMARTSORT_LANG=tr` environment variable.

### Optional: AI mode

```bash
export ANTHROPIC_API_KEY="your-key"     # Windows PowerShell: $env:ANTHROPIC_API_KEY="your-key"
smartsort organize ~/Downloads --ai
```

Privacy note: with `--ai`, only the file name and the first 500 characters of plain-text files are sent to the model, and only for files the rules could not classify. If there is no key, no network, or the model gives an invalid answer, SmartSort quietly falls back to the `Other` folder.

## Project structure

```text
src/smartsort/
  rules.py       extension -> category rules
  organizer.py   plan, apply and undo file moves
  ai.py          optional Claude-based classifier
  i18n.py        English / Turkish messages
  cli.py         command-line interface
tests/           pytest test suite
.github/workflows/ci.yml   runs the tests on every push
```

## Run the tests

```bash
pip install -e ".[dev]"
pytest
```

## Ideas for next steps

- Sort by date (e.g. `2026/10`) as an extra mode
- Custom rules from a config file
- More languages

## About me

I'm **Mert Tuncel**, an Artificial Intelligence Engineering student at International Balkan University in Skopje, North Macedonia. I'm learning Python and building small AI and automation projects.

GitHub: [@Merttuncel1](https://github.com/Merttuncel1)

## License

MIT, see [LICENSE](LICENSE).
