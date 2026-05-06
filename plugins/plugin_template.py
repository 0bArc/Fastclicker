"""
Plugin template for OP AutoClicker Pro.

Drop a .py file in the plugins folder and implement register(app).
You can either return a dict of hooks or implement hook functions
directly on the module.

Available hooks:
- on_app_start(app)
- on_app_exit(app)
- on_plugins_loaded(app)
- on_config_loaded(app, config)
- on_engine_start(app)
- on_engine_stop(app)
- on_engine_resume(app)
- on_clicking_change(app, active)
- on_interval_change(app, value_ms)
- on_bind_change(app, text, key)
- on_click_delay(app, delay_seconds)
- on_error(app, trace)
- on_ui_init(app, layout)
- on_ui_ready(app)

The app object exposes:
- app.state (AppState)
- app.clicker (ClickWorker)
- app.keyboard (KeyboardWorker)
- app.status_box, app.bind_btn, app.interval_input (widgets)
"""


def register(app):
    def on_app_start(app_ref):
        print("[plugin] app started")

    def on_ui_init(app_ref, layout):
        # Add widgets to the provided plugin layout.
        print("[plugin] ui init")

    def on_engine_start(app_ref):
        print("[plugin] engine started")

    return {
        "on_app_start": on_app_start,
        "on_ui_init": on_ui_init,
        "on_engine_start": on_engine_start,
    }
