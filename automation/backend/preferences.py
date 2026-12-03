"""Persist desktop GUI preferences in the current user's application data."""
import json
import os
import tempfile
from pathlib import Path


def _preferences_path():
    if os.name == 'nt':
        root = Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local')
    else:
        root = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config')
    return root / 'STLINK Power Measurements' / 'gui_preferences.json'


def load_preferences():
    path = _preferences_path()
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def save_preferences(settings):
    if not isinstance(settings, dict):
        raise ValueError('GUI preferences must be an object')
    safe_settings = {
        'controls': settings.get('controls', {}),
        'layout': settings.get('layout', 'standalone'),
    }
    if not isinstance(safe_settings['controls'], dict):
        raise ValueError('GUI preference controls must be an object')

    path = _preferences_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent,
                                     prefix='gui_preferences_', suffix='.tmp',
                                     delete=False) as temporary_file:
        json.dump(safe_settings, temporary_file, indent=2)
    temporary = Path(temporary_file.name)
    temporary.replace(path)
    return str(path)
