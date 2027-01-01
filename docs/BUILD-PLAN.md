# Ouvir: build plan

Ten phases plus setup. Each ends with something Kirby can try. Don't start one until the one before it passes. Tick the boxes as you go.

Voice is tested first because it is the biggest risk. If it can't hear Kirby's app names, nothing after it matters.

## Phase 0: Setup

- [x] Kirby approves `docs/DESIGN.md`
- [x] Check what is installed: Python 3.14, Node.js 22.12 or newer, Git, Ollama with `qwen2.5:7b`. Ask before installing what is missing.
- [x] Start a git repository with a `.gitignore`, a Python virtual environment and an empty app that runs
- [x] Create `config.toml` with comments explaining every setting
- [x] Print the Start menu app list. Kirby adds nicknames. If Vuelta isn't listed, ask how Kirby starts it and add its path or address.
- [x] Free Ctrl+Alt+Space from Claude Desktop, or choose other keys
- [x] Fill in the Commands part of `CLAUDE.md`

**Check:** the test commands for both languages run.

## Phase 1: Can it hear Kirby?

A small command-line test, not the real app.

- [x] Record from the microphone, stop after 0.8 seconds of silence, and print the text
- [x] Write 40 test phrases covering every task and all of Kirby's main apps
- [x] Kirby records them once. Keep the recordings out of git.
- [x] Compare `small.en` and `base.en`, with and without word hints: how many are right, and how long each takes
- [x] Add close-name matching for app names and a correction list, then count again
- [x] Score by hand; the real rules come in Phase 3. A phrase is right if the command word and its app, song, artist, number or date all come out correctly after matching. Capitals, punctuation and filler words don't matter.

**Check:** at least 38 of 40 are right by that scoring, and text appears within about 2 seconds of the end of speech.
**Result:** accepted by Kirby with a known gap. Three sets of recordings scored 37, 35 and 36 of 40 by hand (target 38), with about 1 second of wait. Retest in Finish.
**If not:** stop. Show Kirby the misses and the options, such as a larger model, the graphics card or a better microphone.

## Phase 2: The notch

- [x] Frameless window, 300 x 40, top middle, with slide down and up
- [x] Both shortcuts, Esc, and a clear message when a shortcut is taken
- [x] Windows light or dark colors and accent color
- [x] Growing for longer content, choices with arrow keys, and buttons
- [x] Tray icon with Quit; only one copy can run
- [x] Python child process and the messages from the design, with a simple echo reply

**Check:** type a sentence and see it come back. Kirby reviews the look and asks for changes here, while they are cheap.

## Phase 3: Apps, by typing

- [x] The rules step, with tests for many wordings, including ones that must not match
- [x] App list, nicknames, close matches and "Did you mean...?"
- [x] Open, open new window, switch, and normal close, including several windows and the apps that ask first
- [x] Confirm that each action really happened before reporting it

**Check:** open, switch to and close every main app. Close an editor with unsaved text and see the save prompt.

## Phase 4: Voice in the notch

- [ ] Move the working voice code from Phase 1 into the engine
- [ ] Listening, transcribing and result states; time limits; cancel at any moment
- [ ] Clear messages for no microphone and blocked microphone permission

**Check:** repeat the Phase 3 list by voice. Closing the notch turns off the Windows microphone indicator at once.

## Phase 5: Laptop info and browser

- [ ] Storage, battery and installed apps
- [ ] Web search, site list, and spoken addresses
- [ ] Refuse anything that is not `http` or `https`

**Check:** compare storage and battery with Windows Settings. "Open Brave and search for cheap flights" works by voice.

## Phase 6: Music controls

- [ ] First, a tiny test that Windows media controls can be read and used from Python. If not, use media keys.
- [ ] Pause, resume, next, previous
- [ ] Start music from Vuelta and confirm Windows reports it as Spotify. Treat "pause Vuelta" as "pause Spotify".
- [ ] Volume number, up, down, mute, unmute
- [ ] "Play X on YouTube" opens the search results

**Check:** pause and resume Spotify, music started from Vuelta, and a YouTube video in Brave. Skip works for the first two.

## Phase 7: Exact songs on Spotify

- [ ] Guide Kirby through creating the Spotify developer app, using the current official pages. Redirect address: a `http://127.0.0.1` one. If Vuelta already has a developer app, ask whether to reuse it or make a separate one. Separate is safer, because changes to one can't break the other.
- [ ] Sign in through the browser with PKCE, which needs no client secret. Keep the sign-in in Windows Credential Manager.
- [ ] Ask only for permission to read and control playback
- [ ] Search, open Spotify if needed, wait for the device, play, and show title and artist
- [ ] Clear messages for no internet, expired sign-in and no device found

**Check:** 10 songs of Kirby's choice, including two with common titles, starting with Spotify closed. Also "play" plus an artist name, and one unclear title that should offer choices.

## Phase 8: AI for loose wording

- [ ] Ask Ollama with a JSON schema and the fixed action list; check every value
- [ ] Measure 20 loose requests: right action, time when loaded, time after unloading. Run `ollama ps` and note whether it says 100% GPU.
- [ ] Look into the earlier 25-second reply if it happens again
- [ ] Ask first for closes, as the design says
- [ ] Test with Ollama closed: direct commands still work

**Check:** at least 18 of 20 are right or ask correctly, and none does a wrong action without asking. Unrelated requests get "I can't do that yet".

## Phase 9: Reminders and daily use

- [ ] Date reading, with many tests: month ends, leap years, "next Friday", past times, repeats
- [ ] Review the date code in Kirby's older `assistant.pyw` for ideas. It was never tested on Windows.
- [ ] The confirmation card, by click, Enter and voice
- [ ] Safe saving, early alerts, repeats, missed reminders after sleep and restart
- [ ] The list with Delete
- [ ] Loose reminder wording through Ollama, with Python still working out the date
- [ ] Start with Windows, with an on or off setting

**Check:** a 2-minute reminder, a repeating one, and one that comes due while the laptop is asleep. Restart and see that they are still there.

## Phase 10: Wake phrase

This needs only Phase 4, so it can move earlier if Kirby wants it sooner. It is last because it reuses voice that already works.

- [ ] A small command-line test first: detect Kirby's phrase and print each time it hears it
- [ ] Compare "Hey Ouvir" with "Wake up Ouvir". Try spellings such as "OUVIR", "OH VEER" and "O VEER", because the tool is English and may not expect how Kirby says it.
- [ ] Say "hey, over here", "hey, over there", "however" and "oh, very" 5 times each, and count false openings
- [ ] Tune how sensitive it is with Kirby's voice, with music off and on
- [ ] Share one microphone stream between the wake phrase and command recording
- [ ] Open the notch in listening mode, the same way as the shortcut
- [ ] Tray on and off, remembered after restart, and a pause on low battery
- [ ] Measure processor use over 10 minutes and tell Kirby. If it averages over 5%, discuss it before continuing.

**Check:** at least 18 of 20 tries open the notch, and at most 1 false opening in 2 hours of normal use. Turning it off turns off the Windows microphone indicator.
**If not:** switch to "Wake up Ouvir" before changing any code.

## Finish

- [ ] Run every target in section 7 of the design and write down the results
- [ ] Retest the 40 voice phrases (Phase 1 ended at 35 to 37 of 40). Check "open Brave", which failed in two sets.
- [ ] Write a short `README.md`: how to start it, change settings, add an app nickname, and add a new command
- [ ] Kirby uses it for a week and notes every mistake before version 2 starts

## Version 2 ideas (don't build yet)

File and folder search by name, then inside files. Snooze. Spoken replies. Phone alerts. Dictation.
