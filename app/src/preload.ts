// The only door between the page and the rest of the app.
import { contextBridge, ipcRenderer } from "electron";

contextBridge.exposeInMainWorld("ouvir", {
  onMessage: (listener: (message: unknown) => void) =>
    ipcRenderer.on("message", (_event, message) => listener(message)),
  submit: (text: string) => ipcRenderer.send("submit", text),
  choose: (value: string) => ipcRenderer.send("choose", value),
  close: () => ipcRenderer.send("close"),
  closed: () => ipcRenderer.send("closed"),
  resize: (width: number, height: number) => ipcRenderer.send("resize", width, height),
});
