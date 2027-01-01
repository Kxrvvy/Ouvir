"""Every Windows call for apps and windows. Nothing here ever ends a process."""
import ctypes
import os
import time

import psutil
import pythoncom
import pywintypes
import win32api
import win32com.client
import win32con
import win32gui
import win32process
from win32com.propsys import propsys, pscon

from apps import App, Window

CLOAKED = 14  # DWMWA_CLOAKED: on screen according to Windows, but not actually shown
HIDDEN_HOSTS = ("ApplicationFrameWindow", "Windows.UI.Core.CoreWindow")


def apps() -> list[App]:
    folder = win32com.client.Dispatch("Shell.Application").NameSpace("shell:AppsFolder")
    return [App(item.Name, item.Path,
                item.ExtendedProperty("System.Link.TargetParsingPath") or "")
            for item in folder.Items()]


def launch(app: App) -> None:
    # The address comes from the Start menu or config.toml, never from what was said.
    os.startfile(app.path or "shell:AppsFolder\\" + app.id)


def _cloaked(handle: int) -> bool:
    value = ctypes.c_int()
    ctypes.windll.dwmapi.DwmGetWindowAttribute(
        handle, CLOAKED, ctypes.byref(value), ctypes.sizeof(value))
    return bool(value.value)


def _aumid(handle: int) -> str:
    try:
        store = propsys.SHGetPropertyStoreForWindow(handle, propsys.IID_IPropertyStore)
        return store.GetValue(pscon.PKEY_AppUserModel_ID).GetValue() or ""
    except pythoncom.com_error:
        return ""


def windows() -> list[Window]:
    """The windows a person would call open, the most recently used first."""
    found: list[Window] = []

    def look(handle: int, _) -> None:
        title = win32gui.GetWindowText(handle)
        if not title or not win32gui.IsWindowVisible(handle):
            return
        if win32gui.GetWindow(handle, win32con.GW_OWNER):
            return  # a dialog belonging to another window
        if win32gui.GetWindowLong(handle, win32con.GWL_EXSTYLE) & win32con.WS_EX_TOOLWINDOW:
            return
        kind = win32gui.GetClassName(handle)
        if kind in HIDDEN_HOSTS and _cloaked(handle):
            return
        try:
            exe = psutil.Process(win32process.GetWindowThreadProcessId(handle)[1]).exe()
        except psutil.Error:
            exe = ""
        found.append(Window(handle, title, kind, exe, _aumid(handle)))

    win32gui.EnumWindows(look, None)
    return found


def _try_foreground(handle: int) -> bool:
    try:
        win32gui.SetForegroundWindow(handle)
    except pywintypes.error:
        pass
    return win32gui.GetForegroundWindow() == handle


def focus(handle: int) -> bool:
    if win32gui.IsIconic(handle):
        win32gui.ShowWindow(handle, win32con.SW_RESTORE)
    if _try_foreground(handle):
        return True
    # Windows allows the change more readily right after a key press, so tap Alt.
    win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)
    win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
    return _try_foreground(handle)


def close(handle: int) -> None:
    """The same request as clicking the X, so the app can ask to save."""
    try:
        win32gui.PostMessage(handle, win32con.WM_CLOSE, 0, 0)
    except pywintypes.error as error:
        if error.winerror == 5:  # access denied: the window runs as administrator
            raise PermissionError from error
        raise


def is_open(handle: int) -> bool:
    return bool(win32gui.IsWindow(handle) and win32gui.IsWindowVisible(handle))


sleep = time.sleep
