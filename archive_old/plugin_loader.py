import importlib
import pkgutil
import plugins

def load_all_plugins(app):
    for _, name, _ in pkgutil.iter_modules(plugins.__path__):
        mod = importlib.import_module(f"plugins.{name}")
        if hasattr(mod, "router"):
            app.include_router(mod.router)
            print(f"[NEXORA PLUGIN LOADED] -> {name}")
