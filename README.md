# Fastclicker - A Modern, Plugin-Extensible Auto Clicker for Windows

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Build](https://img.shields.io/badge/build-PyInstaller-orange)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![Repo Size](https://img.shields.io/github/repo-size/0bArc/Erelang)
![License](https://img.shields.io/github/license/0bArc/Erelang)

---

## Overview

**Fastclicker** is a high tier, plugin-extensible desktop auto clicker for Windows. It features a modern PyQt5 GUI, robust threading, safe architecture, and a flexible plugin system. Designed for reliability and extensibility, it is suitable for gaming, automation, and productivity tasks.

---

## Features

- **Fast & Reliable:** Uses `pynput` and native Windows APIs for precise, low-latency clicking.
- **Modern GUI:** Built with PyQt5 for a responsive, user-friendly interface.
- **Plugin System:** Easily extend functionality by dropping Python files in the `plugins/` folder.
- **Config Persistence:** Remembers your settings between sessions.
- **Thread-Safe:** Safe architecture for concurrent operations.
- **Customizable:** Supports interval, hotkey binding, and more.

---

## How It Works

- **Core:** The main logic is in [tool.py](tool.py), which manages the GUI, click engine, config, and plugin loading.
- **Clicking:** Uses `pynput` for mouse control and optionally native Windows `SendInput` for advanced users ([lib/click_backend.py](lib/click_backend.py)).
- **Plugins:** [lib/plugin_system.py](lib/plugin_system.py) loads plugins from `plugins/`, wiring them into app events (see [plugins/plugin_template.py](plugins/plugin_template.py)).
- **Persistence:** Saves config to `%APPDATA%/OPAutoClickerPro/config.json`.

---

## Usage

### Prerequisites
- Python 3.8+
- Windows OS
- `pip install -r requirements.txt` (PyQt5, pynput)

### Run from Source
```bash
python tool.py
```

### Build Standalone EXE
```bash
pip install pyinstaller
pyinstaller --onefile --noconsole tool.py
```
The EXE will appear in `dist/`.

### Using Plugins
- Drop a `.py` file in `plugins/` implementing the `register(app)` function.
- See [plugins/plugin_template.py](plugins/plugin_template.py) for available hooks and examples.

---

## Example Plugin
```python
# plugins/new.py
import time
from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt

def register(app):
    label = QLabel("CPS: 0.0")
    label.setAlignment(Qt.AlignLeft)
    def on_ui_init(app_ref, layout):
        layout.addWidget(label)
    def on_click_delay(app_ref, delay_seconds):
        # Update label with clicks per second
        pass
    return {"on_ui_init": on_ui_init, "on_click_delay": on_click_delay}
```

---

## Roadmap
- [x] Core clicker engine
- [x] PyQt5 GUI
- [x] Plugin system
- [x] Config persistence
- [ ] More advanced plugins
- [ ] Cross-platform support

---

## License

This project is licensed under the Apache License. See the [LICENSE](LICENSE) file for details.
