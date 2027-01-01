# Ouvir
Ouvir: a voice and text assistant for Windows 11 that opens apps, controls music, sets reminders and checks laptop info. Runs on local AI with Ollama. Built with TypeScript (Electron) and Python.

It is still being built. So far you can type a request to open, switch to or close an app. Voice, music, reminders and laptop info come later (see `docs/BUILD-PLAN.md`).

## Setup

You need Windows 11, [Git](https://git-scm.com/), [Python 3.14](https://www.python.org/downloads/windows/) and [Node.js 24](https://nodejs.org/). An NVIDIA graphics card is optional, and Ollama is not needed yet.

Run in PowerShell:

```powershell
git clone https://github.com/Kxrvvy/Ouvir.git
cd Ouvir
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install -r engine\requirements.txt
npm --prefix app install
npm --prefix app start
```

## Using it

A dot appears in the system tray (near the clock). Press **Ctrl+Alt+T** and type, for example:

- `open spotify`
- `switch to brave`
- `close calculator`

Press Esc to close the notch. To quit, right-click the dot and choose Quit.

Shortcuts and app nicknames are in `config.toml`. Restart Ouvir after changing it.
