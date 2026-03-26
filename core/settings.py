import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "app.json"
PATH_SETTING_KEYS = ("database_path", "source_root", "backup_root")


def resolve_project_path(raw_value: str) -> str:
    expanded = os.path.expandvars(raw_value.replace("${PROJECT_ROOT}", str(PROJECT_ROOT)))
    path = Path(expanded)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return str(path.resolve())


def load_settings(config_path: Optional[str] = None) -> Dict[str, Any]:
    env_path = os.environ.get("APP_CONFIG_PATH")
    path = Path(config_path or env_path) if (config_path or env_path) else DEFAULT_CONFIG_PATH
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    path = path.resolve()
    with path.open("r", encoding="utf-8") as fh:
        settings = json.load(fh)
    for key in PATH_SETTING_KEYS:
        value = settings.get(key)
        if isinstance(value, str) and value.strip():
            settings[key] = resolve_project_path(value)
    settings["project_root"] = str(PROJECT_ROOT)
    settings["config_path"] = str(path)
    settings["config_dir"] = str(path.parent)
    return settings
