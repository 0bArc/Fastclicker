import time
import random
from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt

def register(app):
    state = {
        "clicks": 0,
        "start_time": None,
        "label": None,
        "base_interval": None,
    }

    # --- helpers -------------------------------------------------

    def current_cps():
        if not state["start_time"]:
            return 0.0
        elapsed = time.time() - state["start_time"]
        if elapsed <= 0:
            return 0.0
        return state["clicks"] / elapsed

    # --- hooks ---------------------------------------------------

    def on_ui_init(app_ref, layout):
        label = QLabel("CPS: 0.0")
        label.setAlignment(Qt.AlignLeft)
        layout.addWidget(label)
        state["label"] = label

    def on_engine_start(app_ref):
        state["clicks"] = 0
        state["start_time"] = time.time()

    def on_engine_stop(app_ref):
        state["start_time"] = None
        if state["label"]:
            state["label"].setText("CPS: 0.0")

    def on_interval_change(app_ref, value_ms):
        # Remember the user configured interval
        state["base_interval"] = float(value_ms)

    def on_clicking_change(app_ref, active):
        if not active:
            state["start_time"] = None

    def on_app_start(app_ref):
        # Wrap clicker delay modifier if available
        clicker = getattr(app_ref, "clicker", None)
        if not clicker:
            return

        original = getattr(clicker, "delay_modifier", None)
        if not original:
            return

        def jittered_delay(delay_seconds):
            # ±5 percent jitter, clamped
            jitter = random.uniform(-0.05, 0.05)
            value = delay_seconds * (1.0 + jitter)
            value = max(0.001, value)
            return original(value)

        clicker.delay_modifier = jittered_delay

    def on_engine_resume(app_ref):
        if not state["start_time"]:
            state["start_time"] = time.time()

    def on_error(app_ref, trace):
        print("[plugin] error:", trace)

    # Delay is seconds between clicks (accurate, low overhead)
    def on_click_delay(app_ref, delay_seconds):
        state["clicks"] += 1
        if state["label"]:
            state["label"].setText(f"CPS: {current_cps():.1f}")

    return {
        "on_app_start": on_app_start,
        "on_ui_init": on_ui_init,
        "on_engine_start": on_engine_start,
        "on_engine_stop": on_engine_stop,
        "on_engine_resume": on_engine_resume,
        "on_interval_change": on_interval_change,
        "on_clicking_change": on_clicking_change,
        "on_error": on_error,
        "on_click_delay": on_click_delay,
    }
