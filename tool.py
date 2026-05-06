import sys
import time
import traceback
import os
import json
import threading
from lib.click_backend import PynputBackend
from lib.plugin_system import PluginManager
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel,
    QLineEdit, QPushButton, QCheckBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QObject
from PyQt5.QtGui import QIntValidator

from pynput.mouse import Button, Controller
from pynput.keyboard import Listener, KeyCode, Key


# ======================================================
# OP AutoClicker Pro
# Credits: Team Stratware
# ======================================================
# Production-grade desktop auto clicker
# Architecture, threading, and safety refactor by Team Stratware


# =========================
# Shared Mouse Controller
# =========================
# OK as a singleton. pynput Controller is thread safe for basic usage.
mouse = Controller()


# =========================
# Config Persistence
# =========================
APP_NAME = "OPAutoClickerPro"
CONFIG_FILE = "config.json"


def get_config_path():
    appdata = os.environ.get("APPDATA")
    base_dir = appdata if appdata else os.path.expanduser("~")
    config_dir = os.path.join(base_dir, APP_NAME)
    os.makedirs(config_dir, exist_ok=True)
    return os.path.join(config_dir, CONFIG_FILE)


def serialize_key(key):
    if isinstance(key, KeyCode) and key.char:
        return {"type": "char", "value": key.char}
    if isinstance(key, Key):
        return {"type": "key", "value": key.name}
    return None


def deserialize_key(data):
    if not isinstance(data, dict):
        return None
    if data.get("type") == "char":
        value = data.get("value")
        if isinstance(value, str) and value:
            return KeyCode.from_char(value)
    if data.get("type") == "key":
        value = data.get("value")
        if isinstance(value, str) and hasattr(Key, value):
            return getattr(Key, value)
    return None


def load_config():
    path = get_config_path()
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except Exception:
        return {}


def save_config(config):
    path = get_config_path()
    try:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(config, handle, indent=2)
    except Exception:
        pass





# =========================
# Click Worker Thread
# =========================
class ClickWorker(QThread):
    set_active = pyqtSignal(bool)
    set_delay = pyqtSignal(float)
    click_delay = pyqtSignal(float)
    error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._active = False
        self._delay = 0.1
        self._running = True
        self._delay_modifier = None
        self._backend = PynputBackend(mouse)
        self._spin_threshold = 0.0002
        self._batch_size = 16
        self._just_activated = False
        self._last_click_time = None
        self._last_click_delay = None
        self._delay_lock = threading.Lock()

        self.set_active.connect(self._on_set_active)
        self.set_delay.connect(self._on_set_delay)

    def _on_set_active(self, value: bool):
        self._active = value
        if value:
            self._just_activated = True

    def _on_set_delay(self, value: float):
        self._delay = value

    def set_delay_modifier(self, func):
        if callable(func):
            self._delay_modifier = func
        else:
            self._delay_modifier = None

    def get_last_click_delay(self):
        with self._delay_lock:
            return self._last_click_delay


    def run(self):
        try:
            next_time = None
            while self._running:
                if self._active:
                    if self._just_activated:
                        next_time = time.perf_counter()
                        self._just_activated = False

                    delay = self._delay
                    if self._delay_modifier:
                        try:
                            delay = float(self._delay_modifier(delay))
                        except Exception:
                            self.error.emit(traceback.format_exc())
                            delay = self._delay

                    if delay < 0:
                        delay = 0

                    now = time.perf_counter()
                    if next_time is None or next_time < now:
                        next_time = now

                    if delay <= 0:
                        for _ in range(self._batch_size):
                            self._backend.click()
                        time.sleep(0)
                        continue

                    self._backend.click()
                    now_click = time.perf_counter()
                    with self._delay_lock:
                        if self._last_click_time is None:
                            self._last_click_delay = delay
                        else:
                            self._last_click_delay = now_click - self._last_click_time
                        self._last_click_time = now_click
                        self.click_delay.emit(self._last_click_delay)
                    next_time += delay

                    sleep_time = next_time - time.perf_counter()
                    if delay >= 0.002:
                        if sleep_time > 0:
                            time.sleep(sleep_time)
                        else:
                            time.sleep(0)
                        continue

                    if sleep_time > self._spin_threshold:
                        time.sleep(sleep_time - self._spin_threshold)
                    while time.perf_counter() < next_time:
                        pass
                else:
                    next_time = None
                    with self._delay_lock:
                        self._last_click_time = None
                        self._last_click_delay = None
                    time.sleep(0.05)
        except Exception:
            self.error.emit(traceback.format_exc())

    def stop(self):
        self._running = False


# =========================
# Keyboard Worker Thread
# =========================
class KeyboardWorker(QThread):
    toggle_requested = pyqtSignal()
    bind_changed = pyqtSignal(str, object)
    error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._running = True
        self._listening_for_bind = False
        self._current_bind = KeyCode.from_char("f")
        self._listener = None

    def run(self):
        def on_press(key):
            if not self._running:
                return False

            try:
                if self._listening_for_bind:
                    self._current_bind = key
                    self._listening_for_bind = False
                    self.bind_changed.emit(self.key_to_text(key), key)
                    return

                if self.keys_equal(key, self._current_bind):
                    self.toggle_requested.emit()
            except Exception:
                self.error.emit(traceback.format_exc())

        try:
            with Listener(on_press=on_press) as listener:
                self._listener = listener
                while self._running:
                    time.sleep(0.05)
        except Exception:
            self.error.emit(traceback.format_exc())

    def request_new_bind(self):
        self._listening_for_bind = True

    def set_bind(self, key):
        # Safe to call before thread start or from UI thread.
        self._current_bind = key

    def stop(self):
        self._running = False
        if self._listener:
            self._listener.stop()

    @staticmethod
    def keys_equal(a, b):
        return type(a) == type(b) and a == b

    @staticmethod
    def key_to_text(key):
        if isinstance(key, KeyCode) and key.char:
            return key.char.upper()
        if isinstance(key, Key):
            return key.name.upper()
        return "UNKNOWN"


# =========================
# Application State Object
# =========================
class AppState(QObject):
    clicking_changed = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self._clicking = False

    def set_clicking(self, value: bool):
        if self._clicking != value:
            self._clicking = value
            self.clicking_changed.emit(value)

    def toggle(self):
        self.set_clicking(not self._clicking)

    @property
    def clicking(self):
        return self._clicking


# =========================
# Main UI
# =========================
class AutoClickerApp(QWidget):
    def __init__(self):
        super().__init__()

        # Workers
        self.clicker = ClickWorker()
        self.keyboard = KeyboardWorker()
        self.state = AppState()
        self._engine_started = False
        self.plugins = PluginManager(self)

        self.init_ui()
        self.connect_signals()

        self.config = load_config()
        self.apply_config()

        self.plugins.load()
        self.plugins.emit("on_config_loaded", self, self.config)
        self.plugins.emit("on_plugins_loaded", self)
        self.plugins.emit("on_ui_init", self, self.plugin_container)
        self.plugins.emit("on_ui_ready", self)
        self.plugins.emit("on_app_start", self)

        # Start threads
        self.clicker.start()
        self.keyboard.start()

    def init_ui(self):
        self.setWindowTitle("OP AutoClicker Pro")
        self.setFixedWidth(320)

        self.setStyleSheet("""
            QWidget {
                background-color: #000000;
                color: #ffffff;
                font-family: Segoe UI;
                font-weight: bold;
            }
            QLineEdit {
                border: 2px solid #ffffff;
                background: #000000;
                padding: 5px;
                color: #ffffff;
            }
            QPushButton {
                border: 2px solid #ffffff;
                background: #000000;
                padding: 10px;
            }
            QPushButton:hover {
                background: #222222;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #ffffff;
            }
            QCheckBox::indicator:checked {
                background-color: #ffffff;
            }
        """)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Click Interval (ms):"))

        self.interval_input = QLineEdit("100")
        self.interval_input.setValidator(QIntValidator(1, 10000))
        layout.addWidget(self.interval_input)

        layout.addWidget(QLabel("Activation Key:"))

        self.bind_btn = QPushButton("[F]")
        layout.addWidget(self.bind_btn)

        self.status_box = QCheckBox("IDLE (Press Hotkey)")
        layout.addWidget(self.status_box)

        self.plugin_container = QVBoxLayout()
        layout.addLayout(self.plugin_container)

        # =========================
        # Footer / Credits
        # =========================
        footer = QLabel("© Team Stratware")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: #888888; font-size: 10px; font-weight: normal;")
        layout.addWidget(footer)

    def connect_signals(self):
        # UI to state
        self.status_box.toggled.connect(self.state.set_clicking)
        self.interval_input.textChanged.connect(self.on_interval_changed)
        self.bind_btn.clicked.connect(self.on_bind_requested)

        # State to workers
        self.state.clicking_changed.connect(self.clicker.set_active)
        self.state.clicking_changed.connect(self.on_clicking_changed)

        # Keyboard to state
        self.keyboard.toggle_requested.connect(self.state.toggle)
        self.keyboard.bind_changed.connect(self.update_bind_button)

        # Error handling
        self.clicker.error.connect(self.on_worker_error)
        self.keyboard.error.connect(self.on_worker_error)

        # Click delay notifications
        self.clicker.click_delay.connect(self.on_click_delay)

    def get_click_delay(self):
        return self.clicker.get_last_click_delay()

    def on_interval_changed(self):
        text = self.interval_input.text().strip()
        if not text:
            return
        try:
            value = int(text)
        except ValueError:
            return
        if value <= 0:
            return
        self.clicker.set_delay.emit(value / 1000.0)
        self.plugins.emit("on_interval_change", self, value)

    def on_bind_requested(self):
        self.bind_btn.setText("PRESS KEY...")
        self.keyboard.request_new_bind()

    def update_bind_button(self, text, key):
        self.bind_btn.setText(f"[{text}]")
        key_data = serialize_key(key)
        if key_data:
            self.config["activation_key"] = key_data
            save_config(self.config)
        self.plugins.emit("on_bind_change", self, text, key)

    def apply_config(self):
        key_data = self.config.get("activation_key")
        key = deserialize_key(key_data)
        if key:
            self.keyboard.set_bind(key)
            self.bind_btn.setText(f"[{self.keyboard.key_to_text(key)}]")

    def on_clicking_changed(self, active):
        self.plugins.emit("on_clicking_change", self, active)
        if active and not self._engine_started:
            self._engine_started = True
            self.plugins.emit("on_engine_start", self)
        elif active and self._engine_started:
            self.plugins.emit("on_engine_resume", self)
        elif not active and self._engine_started:
            self.plugins.emit("on_engine_stop", self)

    def on_worker_error(self, trace):
        self.plugins.emit("on_error", self, trace)
        print("Worker error:")
        print(trace)

    def on_click_delay(self, delay_seconds):
        self.plugins.emit("on_click_delay", self, delay_seconds)

    def closeEvent(self, event):
        if self.state.clicking:
            self.state.set_clicking(False)
        self.plugins.emit("on_app_exit", self)

        self.clicker.stop()
        self.keyboard.stop()

        self.clicker.wait()
        self.keyboard.wait()

        event.accept()


# =========================
# Entry Point
# =========================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AutoClickerApp()
    window.show()
    sys.exit(app.exec_())
