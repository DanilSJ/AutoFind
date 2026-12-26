import json
from urllib.parse import unquote
from random import randint

def get_device_id(cookies: dict[str, str]) -> str:
    raw_value = cookies.get("wb_ssr_context")

    if not raw_value:
        return f"site_11ce{randint(111, 999)}cc6{randint(111, 999)}1d4baba5{randint(111, 999)}fbf73657"

    try:
        data = json.loads(unquote(raw_value))
    except (json.JSONDecodeError, TypeError):
        return f"site_11ce{randint(111, 999)}cc6{randint(111, 999)}1d4baba5{randint(111, 999)}fbf73657"

    device_id = data.get("deviceId")

    if isinstance(device_id, str) and device_id.startswith("site_"):
        return device_id

    return f"site_11ce{randint(111, 999)}cc6{randint(111, 999)}1d4baba5{randint(111, 999)}fbf73657"
