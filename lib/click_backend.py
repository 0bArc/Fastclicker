import os
import ctypes
from ctypes import wintypes


if hasattr(wintypes, "ULONG_PTR"):
    ULONG_PTR = wintypes.ULONG_PTR
else:
    ULONG_PTR = ctypes.c_ulonglong if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_ulong


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("mi", MOUSEINPUT)]

from pynput.mouse import Button


def is_windows():
    return os.name == "nt"


class PynputBackend:
    def __init__(self, mouse):
        self._mouse = mouse

    def click(self, double_click=False):
        self._mouse.click(Button.left)
        if double_click:
            self._mouse.click(Button.left)


class SendInputBackend:
    INPUT_MOUSE = 0
    MOUSEEVENTF_LEFTDOWN = 0x0002
    MOUSEEVENTF_LEFTUP = 0x0004

    def __init__(self):
        self._send_input = ctypes.windll.user32.SendInput

    def _send(self, flags):
        inputs = (INPUT * 1)()
        inputs[0].type = self.INPUT_MOUSE
        inputs[0].mi = MOUSEINPUT(0, 0, 0, flags, 0, 0)
        self._send_input(1, ctypes.byref(inputs), ctypes.sizeof(INPUT))

    def click(self, double_click=False):
        self._send(self.MOUSEEVENTF_LEFTDOWN)
        self._send(self.MOUSEEVENTF_LEFTUP)
        if double_click:
            self._send(self.MOUSEEVENTF_LEFTDOWN)
            self._send(self.MOUSEEVENTF_LEFTUP)
