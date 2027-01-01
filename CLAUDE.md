# Ouvir

Ouvir (said roughly "oh-VEER") is a local Windows 11 assistant for one person, Kirby. A shortcut or wake phrase opens a notch at the top of the screen; Kirby speaks or types; it opens apps, plays music, sets reminders and answers questions about the laptop.

- What to build: `docs/DESIGN.md`. It wins if anything here disagrees.
- What to do next: `docs/BUILD-PLAN.md`

## How to work with Kirby

- Kirby wants to understand and edit this code. Before each phase, explain in plain words what you will build and why. Afterwards, walk through the main files and suggest one small change for Kirby to try alone.
- Do **one phase at a time**. Stop at its checks and wait for Kirby to say they passed.
- Do only what the phase asks. Suggest extras; don't build them.
- If the design is unclear or something doesn't work as it says, stop and ask, with options to pick from. Don't quietly work around it.
- Say what you tested and what you did not. Voice, windows and sound can only be confirmed by Kirby on the real laptop.
- Look up current documentation before using a library or the Spotify API. They change often.
- Ask before installing anything that is not listed in the design.

## Rules that never bend

- No code that deletes, moves or renames Kirby's files. The assistant may only write its own files, listed in the design.
- Never run text from the model or from speech as a command. No `shell=True`, `eval` or `exec`. Actions come from a fixed list in code.
- Check every value the model returns before using it.
- Never save a reminder without Kirby's yes.
- Close apps with a normal close request. Never kill a process.
- Report success only after checking it happened.
- No passwords, tokens or Spotify details in the project folder or in git.
- Python works out all dates. The model never does.
- Wake phrase listening never saves, logs or sends sound, and can always be turned off.
- Speech and AI stay on this laptop. Never use an Ollama cloud model.

## Layout

```
app/          TypeScript + Electron: notch, shortcuts, tray
engine/       Python: voice, understanding, actions, reminders
engine/tests/
config.toml   settings, nicknames, corrections
docs/
```

- Messages between the two halves are listed in the design. Change both sides and that table together.
- Python prints only messages to stdout. Everything else goes to the log.
- All decisions belong in Python. TypeScript only displays and passes on input.
- Electron: keep `contextIsolation` on and `nodeIntegration` off, and use a small preload file.

## Code style

- Small files with one job each. Clear names over short ones.
- Type hints in Python, `strict` in TypeScript.
- Comments explain why, not what.
- Prefer the standard library and simple code over patterns and frameworks.
- Put Windows-only calls behind small functions, so the logic can be tested without them.
- Write the test first for anything with logic: rules, dates, reminders, matching.

## Commands

Run from the project folder, in PowerShell.

| Task | Command |
|---|---|
| Create the Python environment (once) | `py -3.14 -m venv .venv` |
| Install Python packages | `.venv\Scripts\python -m pip install -r engine\requirements.txt` |
| Install app packages | `npm --prefix app install` |
| Run the app | `npm --prefix app start` |
| Test Python | `.venv\Scripts\python -m pytest engine` |
| Test TypeScript | `npm --prefix app test` |
| Voice test: say one thing | `.venv\Scripts\python engine\phrase_test.py try` |
| Voice test: record the 40 phrases | `.venv\Scripts\python engine\phrase_test.py record` |
| Voice test: compare the models | `.venv\Scripts\python engine\phrase_test.py score` |

## Git

Commit after each passed phase with a plain message. Never push unless Kirby asks.
