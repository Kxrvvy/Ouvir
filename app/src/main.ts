// The notch window, shortcuts and tray. Decisions about requests belong in Python.
import {
  app, BrowserWindow, globalShortcut, ipcMain, Menu, nativeImage, screen,
  systemPreferences, Tray,
} from "electron";
import path from "node:path";
import { startEngine } from "./engine";
import { nextMode, type Mode } from "./logic";

let notch: BrowserWindow;
let tray: Tray; // kept here so it is not garbage collected
let engine: ReturnType<typeof startEngine>;
let mode: Mode = "closed";
let requestId = 0;
// Asking Windows for the size back grows it by a pixel on scaled screens, so remember it.
let size = { width: 300, height: 40 };

const show = (message: ToNotch) => notch.webContents.send("message", message);
const accent = () => `#${systemPreferences.getAccentColor().slice(0, 6)}`;
const paintAccent = () =>
  notch.webContents.executeJavaScript(
    `document.documentElement.style.setProperty("--accent", ${JSON.stringify(accent())})`,
  );

function open(next: "voice" | "type") {
  mode = next;
  requestId += 1;
  const { workArea } = screen.getDisplayNearestPoint(screen.getCursorScreenPoint());
  const x = Math.round(workArea.x + (workArea.width - size.width) / 2);
  notch.setBounds({ x, y: workArea.y, ...size });
  show({ type: "open", mode: next });
  notch.show();
  notch.focus();
  if (next === "voice") engine.send({ type: "listen", id: requestId });
}

function close() {
  if (mode === "closed") return;
  mode = "closed";
  engine.send({ type: "cancel", id: requestId });
  requestId += 1; // replies to the cancelled request no longer match
  show({ type: "close" }); // the page slides up, then answers "closed"
}

function press(pressed: "voice" | "type") {
  if (nextMode(mode, pressed) === "closed") return close();
  if (mode !== "closed") engine.send({ type: "cancel", id: requestId });
  open(pressed);
}

function showError(message: string) {
  if (mode === "closed") open("type");
  show({ type: "error", message });
}

function registerShortcuts(shortcuts: { listen: string; type: string }) {
  globalShortcut.unregisterAll();
  const failed = [
    { keys: shortcuts.listen, pressed: "voice" as const },
    { keys: shortcuts.type, pressed: "type" as const },
  ].filter(({ keys, pressed }) => {
    try {
      return !globalShortcut.register(keys, () => press(pressed));
    } catch {
      return true; // not a valid key combination
    }
  });
  if (failed.length) {
    const keys = failed.map((shortcut) => shortcut.keys).join(" and ");
    showError(`Cannot use ${keys}. Another app may have it. Change it in config.toml.`);
  }
}

function fromEngine(message: FromEngine) {
  if (message.type === "ready") return registerShortcuts(message.shortcuts);
  if (message.type === "error") return showError(message.message);
  if (message.id === requestId) show(message);
}

function trayIcon() {
  const size = 16;
  const pixels = Buffer.alloc(size * size * 4); // blue, green, red, alpha
  const color = parseInt(accent().slice(1), 16);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      if (Math.hypot(x - 7.5, y - 7.5) <= 7) {
        pixels.set([color & 255, (color >> 8) & 255, color >> 16, 255], (y * size + x) * 4);
      }
    }
  }
  return nativeImage.createFromBitmap(pixels, { width: size, height: size });
}

function createNotch() {
  notch = new BrowserWindow({
    width: 300,
    height: 40,
    show: false,
    frame: false,
    transparent: true,
    resizable: false,
    maximizable: false,
    fullscreenable: false,
    skipTaskbar: true,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
      backgroundThrottling: false, // lets the page measure itself while hidden
    },
  });
  notch.setAlwaysOnTop(true, "screen-saver");
  notch.on("close", () => (mode = "closed"));

  ipcMain.on("submit", (_event, text: unknown) => {
    if (typeof text !== "string" || mode === "closed") return;
    requestId += 1;
    engine.send({ type: "text", id: requestId, text });
  });
  ipcMain.on("choose", (_event, value: unknown) => {
    if (typeof value === "string") engine.send({ type: "choose", id: requestId, value });
  });
  ipcMain.on("close", close);
  ipcMain.on("closed", () => {
    if (mode === "closed") notch.hide();
  });
  ipcMain.on("resize", (_event, width: number, height: number) => {
    const { x, y } = notch.getBounds();
    size = { width: Math.ceil(width), height: Math.ceil(height) };
    notch.setBounds({ x, y, ...size });
  });
  return notch.loadFile(path.join(__dirname, "..", "index.html"));
}

if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  // Starting Ouvir again just opens the notch of the one already running.
  app.on("second-instance", () => open("type"));
  app.on("will-quit", () => {
    globalShortcut.unregisterAll();
    engine?.stop();
  });
  app.whenReady().then(async () => {
    await createNotch();
    await paintAccent();
    systemPreferences.on("accent-color-changed", () => {
      paintAccent();
      tray.setImage(trayIcon());
    });
    tray = new Tray(trayIcon());
    tray.setToolTip("Ouvir");
    tray.setContextMenu(Menu.buildFromTemplate([{ label: "Quit", click: () => app.quit() }]));
    engine = startEngine(fromEngine);
  });
}
