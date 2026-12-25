"""Machine-local AI preferences. Never included in the distributable."""
import json
import ipaddress
import os
from pathlib import Path
from urllib.parse import urlsplit

SETTINGS_PATH = Path(__file__).resolve().parents[2] / 'local-settings.json'
DEFAULTS = {'provider':'ollama', 'endpoint':'http://127.0.0.1:11434', 'model':'', 'api_key':''}


def load_settings():
    if not SETTINGS_PATH.exists(): return dict(DEFAULTS)
    return {**DEFAULTS, **json.loads(SETTINGS_PATH.read_text(encoding='utf-8'))}


def validate_settings(data):
    endpoint = data['endpoint'].strip().rstrip('/')
    parts = urlsplit(endpoint)
    if parts.scheme not in ('http','https') or not parts.hostname or parts.username or parts.password or parts.query or parts.fragment:
        raise ValueError('Use an HTTP or HTTPS base URL without credentials, query, or fragment.')
    if data['provider'] not in ('ollama','openai'):
        raise ValueError('Choose Ollama or OpenAI-compatible.')
    try: local = ipaddress.ip_address(parts.hostname).is_loopback
    except ValueError: local = parts.hostname.lower() == 'localhost'
    if not local and parts.scheme != 'https':
        raise ValueError('Remote AI endpoints must use HTTPS.')
    if not local and not data.get('remote_confirmed'):
        raise ValueError('Confirm that notice text may be sent to the remote endpoint.')
    if data['provider']=='openai' and not data['model'].strip():
        raise ValueError('Enter the model name for this endpoint.')
    return {key: value for key,value in {**data,'endpoint':endpoint,'model':data['model'].strip()}.items() if key in DEFAULTS}


def save_settings(data):
    settings = validate_settings(data)
    temporary = SETTINGS_PATH.with_suffix('.tmp')
    temporary.write_text(json.dumps(settings, indent=2), encoding='utf-8')
    os.replace(temporary, SETTINGS_PATH)
    return settings
