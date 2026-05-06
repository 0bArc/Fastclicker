from PyQt5.QtWidgets import QLabel


class RedThemePlugin:
    def __init__(self, app):
        self.app = app

    def on_ui_init(self, app, layout):
        title = QLabel("RED THEME ENABLED")

        title.setStyleSheet("""
            QLabel {
                color: #ff3333;
                font-size: 11px;
                font-weight: bold;
                padding-top: 4px;
            }
        """)

        layout.addWidget(title)

    def on_ui_ready(self, app):
        # Clear previous stylesheet completely
        app.setStyleSheet("")

        style = """
        QWidget {
            background-color: #111111;
            color: #ff4444;
            font-family: Segoe UI;
            font-weight: bold;
        }

        QLabel {
            color: #ff4444;
            font-size: 12px;
        }

        QLineEdit {
            border: 2px solid #ff4444;
            background-color: #000000;
            color: #ffffff;
            padding: 6px;
            border-radius: 8px;
            selection-background-color: #ff4444;
        }

        QPushButton {
            border: 2px solid #ff4444;
            background-color: #1a1a1a;
            color: #ffffff;
            padding: 10px;
            border-radius: 10px;
        }

        QPushButton:hover {
            background-color: #330000;
        }

        QPushButton:pressed {
            background-color: #550000;
        }

        QCheckBox {
            color: #ffffff;
            spacing: 8px;
            font-size: 12px;
        }

        QCheckBox::indicator {
            width: 18px;
            height: 18px;
            border: 2px solid #ff4444;
            border-radius: 5px;
            background-color: #000000;
        }

        QCheckBox::indicator:checked {
            background-color: #ff4444;
        }
        """

        app.setStyleSheet(style)

        # Force refresh
        app.style().unpolish(app)
        app.style().polish(app)

        # Update widgets manually
        for widget in app.findChildren(object):
            try:
                widget.style().unpolish(widget)
                widget.style().polish(widget)
                widget.update()
            except Exception:
                pass

        app.update()

        print("[RedThemePlugin] Loaded")


def register(app):
    return RedThemePlugin(app)