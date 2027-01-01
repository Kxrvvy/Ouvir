# Ouvir: design

Status: approved by Kirby. Date: 2026-12-31.

Items marked **(call)** were chosen by Claude, not by Kirby. Change any of them.

## 1. What this is and why

Ouvir (Portuguese for "to hear" or "to listen", said roughly "oh-VEER") is a personal assistant for one Windows 11 laptop. Kirby presses a shortcut, a small notch slides down from the top of the screen, Kirby says or types a request, and the laptop does it.

**Why:** to say "open Spotify" and have it happen, without hunting through menus or typing names.

**It fails if** it mishears, does the wrong thing, or can't do something simple like opening an app. Accuracy comes before features and looks.

**Second goal:** Kirby wants to understand and edit the code, so readable beats clever.

## 2. Version 1 scope

| Area | Included |
|---|---|
| Starting it | Shortcut, or a spoken wake phrase that can be turned off |
| Apps | Open, close, switch to |
| Browser | Search the web, open a website |
| Music | Play an exact song or an artist on Spotify; find a video on YouTube; pause, resume, next, previous, volume |
| Reminders | One-time and repeating, laptop only |
| Laptop info | Free storage, battery, installed apps |

**Not in version 1:** all file and folder search (version 2), searching inside files, spoken replies, phone alerts, dictating into other apps, several commands in one sentence, general chat, languages other than English.

**It must never:**
- delete, move or rename files (there is no code for this at all)
- run a command, script or code written by the AI model
- force-quit an app
- take extra steps that were not asked for
- say something was done when it was not

## 3. The laptop

- MSI Katana A15 AI, Ryzen 7 8845HS, 16 GB RAM, RTX 4060 Laptop with 8 GB
- Windows 11 Home 26H2
- Ollama installed, with `qwen2.5:7b` tested. It uses about 5 GB of graphics memory.
- In testing, model replies took 0.8 to 25 seconds. The cause of the slow ones is unknown.
- No gaming, so graphics memory is usually free.
- Internet is allowed when a task needs it. Speech recognition and AI stay on the laptop.

## 4. How it looks and behaves

```
              top middle of the screen
        ┌──────────────────────────────────┐
        │  ●  Listening...                 │   300 x 40
        └──────────────────────────────────┘

        ┌──────────────────────────────────┐
        │  Save this reminder?             │   grows downward
        │  Pay rent                        │   only when needed
        │  Due    Tue 5 Jan 2027, 9:00 AM  │
        │  Alert  Mon 4 Jan 2027, 9:00 AM  │
        │  [ Save ]  [ Cancel ]            │
        └──────────────────────────────────┘
```

- Starts at 300 x 40 px, centered at the top. It slides down to open and up to close (about 200 ms) **(call)**.
- Width stays 300. Height grows to at most 400, then scrolls **(call)**.
- Colors follow Windows light or dark mode and the accent color, and update live.
- It appears on the screen that has the mouse pointer, above other windows **(call)**.
- These are first-draft looks. Keep size, timing and spacing together in one CSS file so they are easy to change.

### Shortcuts

| Keys | Does |
|---|---|
| Ctrl+Alt+Space | Opens the notch and starts listening |
| Ctrl+Alt+T | Opens the notch for typing |
| The same keys again, or Esc | Cancels and closes |
| The other shortcut while open | Switches between voice and typing **(call)** |

Both are changeable in `config.toml`.

**Known conflict:** Claude Desktop on Windows uses Ctrl+Alt+Space by default. Turn it off in Claude under Settings > Desktop app > Quick access shortcut > No shortcut (System in older versions), or pick other keys in `config.toml`. If a shortcut is taken, the assistant must say so in the notch, not fail silently.

### Wake phrase

Saying the wake phrase does the same as Ctrl+Alt+Space: the notch opens and listens, hands-free.

- The phrase is set in `config.toml`. Default: "Hey Ouvir". Backup if it fails its test: "Wake up Ouvir" **(call)**. "Ouvir" is not an English word and the listening tool is English, so it may need a sound-alike spelling. It is also close to "over", as in "hey, over here".
- After the phrase, wait for "Listening..." before speaking the command. Saying it all in one breath is not in version 1 **(call)**.
- It only opens the notch. It never acts by itself, so a false trigger just closes after 6 seconds.
- It can be turned on or off from the tray icon, and the choice is remembered. The icon shows which it is.
- **While it is on, the microphone is always on**, and Windows shows its microphone indicator. Sound is checked on the laptop for the phrase only, never saved, logged or sent.
- It ignores the phrase while the notch is already open.
- It pauses on battery below 20%, and the tray icon says so **(call)**.
- If it can't start, the shortcuts must still work.

### A voice request

1. The notch opens and shows "Listening...". It must not say this until the microphone is really recording.
2. Kirby speaks. After about 0.8 seconds of silence it stops recording **(call)**.
3. The recognized text appears.
4. It acts and shows a short result, such as "Opened Spotify".
5. It closes 2 seconds after a success. Errors, questions and lists stay until answered or closed **(call)**.

If nobody speaks for 6 seconds after opening, it closes. A recording never runs past 15 seconds **(call)**.
Closing stops recording at once (only wake phrase listening continues, if it is on) and cancels a request that has not acted yet. An action that has already happened is not undone.

### When it isn't sure

It never guesses. It shows up to 5 choices ("Did you mean...?") that can be clicked or picked with the arrow keys and Enter. If nothing is close, it says what it heard and stays open so the text can be corrected by typing.

## 5. What each task does

### Apps
- Finds apps from the Windows Start menu list, plus nicknames in `config.toml`.
- Kirby's main apps: Brave, Git Bash, VS Code, Docker Desktop, Spotify, Teams, Claude, Command Prompt, and Vuelta.
- Vuelta is an app Kirby made that controls Spotify. If it isn't in the Start menu, `config.toml` can give a nickname a program path or web address instead. Only Kirby adds these; the model and speech never can.
- "Open X": brings X to the front if it is running, otherwise starts it. "Open a new X window" always starts another **(call)**.
- "Switch to X": brings X to the front. If it isn't running, it says so and offers to open it.
- "Close X": asks the window to close normally, so "save your work?" prompts still appear. If X has several windows, it lists them with an "All" choice **(call)**.
- Command Prompt, Git Bash and Terminal always ask before closing, because they can end a running job without a warning. The apps that ask first are a list in `config.toml` **(call)**.
- Command Prompt opens inside Windows Terminal on this laptop, so it is recognised by the title of the active tab. Closing that window closes every tab in it, and the question says so.
- Some apps, such as Teams, Spotify and Docker Desktop, may keep running near the clock after closing. That is normal. The result says "Closed the window", not "Quit".
- An app running as administrator may refuse to be switched to or closed. Say so plainly.
- "Open cmd" only opens the window. The assistant never types into it.

### Browser
- "Search for cheap flights" or "open Brave and search for cheap flights": opens the results page in Brave.
- "Go to YouTube": opens a site from a short list in `config.toml`, or a spoken address such as "github dot com".
- If a name is not in the list and is not an address, it searches for it instead of inventing an address **(call)**.
- Search engine: Brave Search **(call)**, changeable in `config.toml`.
- Only `http` and `https` addresses can be opened.

### Music
- "Play [song]" or "play [song] by [artist]": Spotify by default **(call)**. Uses Spotify's Web API, which needs Premium (Kirby has it), a free developer app and a one-time sign-in.
- If Spotify is closed, it opens Spotify, waits up to 15 seconds for it to be ready, then plays.
- If the title clearly matches what was heard, it plays and shows the title and artist. If several different songs fit equally well or none is close, it shows up to 5 to choose from **(call)**.
- "Play Adele" or "something by Adele": plays that artist. If a name could be an artist or a song, it asks. Albums and playlists are not in version 1 **(call)**.
- "Play [something] on YouTube": opens YouTube's search results in Brave, and Kirby clicks the video **(call)**. Picking a video automatically needs another service, so it is left out.
- "Play music" with no name: resumes what was playing. If nothing was, it opens Spotify.
- Pause, resume, next and previous use Windows' own media controls, so they work for both Spotify and YouTube. They act on what is playing now. If a player doesn't offer a control, it says so.
- **Vuelta:** it controls the Spotify app, and the sound comes from Spotify. So these same controls work on music started from Vuelta, with no Vuelta-specific code. Phase 6 confirms it.
- "Pause Vuelta" or "skip on Spotify" acts on Spotify in both cases **(call)**. "Open Vuelta" and "close Vuelta" still mean the Vuelta app.
- "Volume 40", "volume up", "volume down", "mute", "unmute": change the laptop's overall volume. Up and down move by 10 **(call)**.

### Reminders
- Understands: "in 20 minutes", "tomorrow at 5pm", "on January 5", "next Friday", "every day at 8am", "every weekday", "every Monday", "every month on the 5th", and "a day before".
- Code works out every date. The model must not: in testing it made up the year 2023.
- **It always shows the task, due time, early alert and repeat, and saves only after a yes.** Yes means clicking Save, pressing Enter, or saying "save" or "yes" when the request was spoken. Anything else is not a yes.
- After a spoken request, the microphone reopens by itself for up to 6 seconds when the card appears, and the notch shows "Listening...". If nothing clear is heard, the microphone turns off and the card stays, unsaved, for a click or Enter. After a typed request the microphone stays off **(call)**.
- No time given: 9:00 AM. No early alert given: one day before if it is due more than 24 hours away and does not repeat; otherwise only when due **(call)**.
- A repeating reminder on the 31st uses the last day of shorter months **(call)**.
- When due, the notch slides down with the reminder and a short sound. It stays until dismissed and does not take over the keyboard.
- "Show my reminders" lists them with a Delete button, which asks once before deleting.
- Missed while the laptop was off or asleep: shown at the next start or wake, marked "Missed". A repeating one shows only its latest missed time **(call)**.
- No snooze in version 1.

**Limit:** nothing can alert while the laptop is off, asleep, or the assistant isn't running. Keep rent and other important dates in a phone calendar too.

### Laptop info
- "How much storage is left?": free and total for each drive.
- "What's my battery?": percent, and whether it is charging.
- "What apps are installed?": a scrolling list with a count, from the Start menu.
- "Is [app] installed?": yes or no, with close matches.

## 6. How it is built

### Approaches considered

| Approach | Good | Costs |
|---|---|---|
| Python with a Qt window | One language, simplest to run | The look is harder to style |
| C# Windows app | Fits Windows best | Stricter to learn, fewer local voice tools |
| **TypeScript + Python (Kirby's choice)** | Notch is easy to style; Python is strong for voice and AI | Two languages and a link between them |

Inside the chosen approach, **Electron** draws the notch **(call)**. Tauri is lighter but adds a third language, Rust. The cost is a few hundred MB of memory.

### The two halves

```
 app/  TypeScript + Electron              engine/  Python
 ──────────────────────────               ───────────────────────────
 shortcuts, notch, animation,   messages  microphone and speech to text
 colors, tray icon,           <─────────> understanding the request
 starting with Windows                    doing it, reminders, all decisions
```

- Electron starts Python as a child process and closes it on quit. If Python stops, Electron shows an error and restarts it once.
- They exchange one JSON message per line over stdin and stdout, in UTF-8. No network port is opened.
- Python writes only messages to stdout. Logs go to a file.
- All decisions live in Python. TypeScript only shows things and passes on what was pressed.
- Only one copy of the assistant can run.

### Messages

Every message has a `type`. A request and everything about it share an `id`, so late replies to a cancelled request are ignored.

| Direction | `type` | Other fields |
|---|---|---|
| to Python | `listen` | `id`, optional `answers` (the `id` of the open question it replies to) |
| to Python | `wake_enabled` | `on` |
| to Python | `text` | `id`, `text` |
| to Python | `choose` | `id`, `value` (from a choice or button) |
| to Python | `cancel` | `id` |
| to Python | `dismiss` | `reminder_id`, `kind` (`early` or `due`) |
| to app | `ready` | `shortcuts`, `start_with_windows`, `wake_enabled` |
| to app | `wake` | none: the phrase was heard, so open the notch and send `listen` |
| to app | `wake_state` | `state` (`on`, `off`, `paused`, `failed`) |
| to app | `status` | `id`, `state` (`listening`, `transcribing`, `thinking`, `working`) |
| to app | `heard` | `id`, `text` |
| to app | `result` | `id`, `ok`, `message`, optional `items` |
| to app | `ask` | `id`, `message`, `details`, `choices` (each has `label` and `value`), `voice_reply` (true: the app sends `listen` with `answers`) |
| to app | `alert` | `reminder_id`, `kind`, `task`, `due`, `missed` |
| to app | `error` | `message` (not tied to a request) |

### Understanding a request

```
text -> 1. simple rules -> clear match? -> do it
                              | no
                              v
        2. Ollama picks one action from a fixed list -> code checks it -> do it, or ask
```

- Rules handle direct wording ("open spotify", "pause", "volume 40", "battery") in well under a second, with no AI.
- Ollama handles loose wording, such as "I want to listen to something by Adele". Its reply is limited by a JSON schema to the actions in section 2, plus "unknown".
- The model only fills in an action and its details. Python checks both. App names must match the real app list. Unknown actions are refused.
- An app close or reminder understood through the model always asks first. Both are harder to undo **(call)**.
- Rules must keep working when Ollama is closed.
- Ollama loads only when needed and unloads after 5 minutes idle, which is its normal behavior. The first AI request after that is slower, so show "Thinking...". Give up after 30 seconds with a clear message **(call)**.

### Voice

- `faster-whisper` with the `small.en` model on the graphics card. It takes about 0.4 GB beside `qwen2.5:7b`, and text appears about 1 second after speech ends (about 2.5 on the processor). If the graphics card can't be used, it falls back to the processor. Phase 1 also tried `base.en`, `large-v3-turbo` and `distil-large-v3`; all were less accurate on Kirby's voice.
- Loaded at startup and kept loaded, so listening starts quickly.
- Main app names and the one-word commands (pause, resume, mute) are given to it as hints. Longer command words such as "remind me" are not, because the model then left them out.
- Close mishearings ("spot if I") are fixed by matching against the app list, and by a correction list in `config.toml`.
- The wake phrase uses `sherpa-onnx` keyword spotting **(call)**: it runs offline, supports Windows and lets Kirby choose the phrase without training a model. `faster-whisper` is too heavy to run all day. One part of the engine owns the microphone and shares the sound, so the two don't compete for it.
- Recordings stay in memory and are never saved, except in the Phase 1 test, where Kirby chooses to record samples.

### Files on the laptop

| What | Where |
|---|---|
| Settings and nicknames | `config.toml` in the project folder |
| Reminders | `%LOCALAPPDATA%\Ouvir\reminders.json` |
| Log | `%LOCALAPPDATA%\Ouvir\log.txt`, kept under 1 MB |
| Spotify sign-in | Windows Credential Manager, through the `keyring` package, never in the project folder |

Reminders are written to a temporary file and then swapped in, so a crash cannot leave half a file. A damaged file is kept as a backup, and Kirby is told.

The log records the action and any error. It does not record full spoken text unless `debug = true`.

### Libraries

Python 3.14: `faster-whisper`, `nvidia-cublas-cu12`, `sherpa-onnx`, `sounddevice`, `rapidfuzz`, `psutil`, `pywin32`, `pycaw`, `winrt-Windows.Media.Control`, `keyring`, `pytest`.
Node.js 22.12 or newer: `electron`, `typescript`, `vitest`. No React or other UI framework **(call)**, because the notch is small and plain TypeScript is easier to learn from.

## 7. How we know it works

Targets on Kirby's own laptop. The times are goals **(call)**; adjust them if the hardware disagrees.

| Check | Target |
|---|---|
| 40 spoken commands using Kirby's real apps, in a normal room | At least 38 do the right thing or ask correctly |
| Wrong action done without asking (a wrong song counts) | 0 of 40 |
| Notch visible after the shortcut | Under 0.3 seconds |
| Simple command acts after Kirby stops speaking | Under 3 seconds |
| Reminder still there after a restart | Always |
| Wake phrase, said 20 times from normal sitting distance | At least 18 open the notch |
| False openings during 2 hours of normal use, including music and video | At most 1 |
| Closing an app with unsaved work | The save prompt appears |

## 8. Known risks

1. **Hearing app names.** Names like "Vuelta" or "Git Bash" are easy to mishear. This is why voice is tested first.
2. **Bringing a window to the front.** Windows sometimes blocks this and flashes the taskbar instead. Detect it and say so.
3. **Spotify's rules change.** They changed twice in 2026. Keep all Spotify code in one file, so pause and skip keep working without it.
4. **Slow model replies.** Phase 8 measures this before anything relies on it.
5. **Reading Windows media controls from an ordinary desktop program.** Microsoft's page lists an app permission and doesn't explain desktop programs. Try it at the start of Phase 6. If it is blocked, send the keyboard's media keys instead.

6. **Wake phrase and music.** Laptop speakers sit close to the microphone, so loud music can hide the phrase, and lyrics can set it off. The shortcut stays the dependable way in.

## 9. Left to the builder

File layout inside each half, function names, exact spacing, icon, sound, and the wording of short messages.

## Sources

- [Spotify: Premium and app setup](https://developer.spotify.com/personal/documentation/web-api/concepts/apps)
- [Spotify: changes in December 2026](https://developer.spotify.com/documentation/web-api/references/changes/december-2026)
- [Claude Desktop shortcut](https://claude.com/docs/desktop/quick-entry.md)
- [Electron: shortcuts already in use](https://www.electronjs.org/docs/latest/api/global-shortcut)
- [Windows media controls](https://learn.microsoft.com/en-us/uwp/api/windows.media.control.globalsystemmediatransportcontrolssessionmanager)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- [sherpa-onnx: custom wake phrases](https://k2-fsa.github.io/sherpa/onnx/kws/index.html)
- [Ollama: structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
