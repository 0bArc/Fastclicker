import importlib.util
import os
import traceback


DEFAULT_HOOKS = [
    "on_app_start",
    "on_app_exit",
    "on_plugins_loaded",
    "on_config_loaded",
    "on_engine_start",
    "on_engine_stop",
    "on_engine_resume",
    "on_clicking_change",
    "on_interval_change",
    "on_bind_change",
    "on_click_delay",
    "on_error",
    "on_ui_init",
    "on_ui_ready",
]


class PluginManager:
    def __init__(self, app, plugins_dir=None, hook_names=None):
        self.app = app
        self.plugins_dir = plugins_dir or os.path.join(
            os.path.dirname(__file__), "..", "plugins"
        )
        self.hook_names = list(hook_names or DEFAULT_HOOKS)
        self.hooks = {name: [] for name in self.hook_names}

    def load(self):
        plugins_dir = os.path.normpath(self.plugins_dir)
        if not os.path.isdir(plugins_dir):
            return

        for name in os.listdir(plugins_dir):
            if not name.endswith(".py") or name.startswith("_"):
                continue
            path = os.path.join(plugins_dir, name)
            module_name = f"plugin_{os.path.splitext(name)[0]}"
            try:
                spec = importlib.util.spec_from_file_location(module_name, path)
                if not spec or not spec.loader:
                    continue
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                register = getattr(module, "register", None)
                if callable(register):
                    plugin_obj = register(self.app)
                    if plugin_obj is not None:
                        self._collect_hooks(plugin_obj)
                else:
                    self._collect_hooks(module)
            except Exception:
                traceback.print_exc()

    def emit(self, name, *args):
        for handler in self.hooks.get(name, []):
            try:
                handler(*args)
            except Exception:
                traceback.print_exc()

    def _collect_hooks(self, plugin_obj):
        if isinstance(plugin_obj, dict):
            for name in self.hook_names:
                handler = plugin_obj.get(name)
                if callable(handler):
                    self.hooks[name].append(handler)
            return

        for name in self.hook_names:
            handler = getattr(plugin_obj, name, None)
            if callable(handler):
                self.hooks[name].append(handler)
