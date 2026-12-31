import { app, BrowserWindow } from "electron";
import path from "node:path";

app.whenReady().then(() => {
  const window = new BrowserWindow({
    width: 400,
    height: 200,
    webPreferences: { contextIsolation: true, nodeIntegration: false },
  });
  window.loadFile(path.join(__dirname, "..", "index.html"));
});

app.on("window-all-closed", () => app.quit());
