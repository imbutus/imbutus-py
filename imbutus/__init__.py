"""Client for the imbutus API. Default base URL: https://imbutus.com."""
import json
import os
import urllib.error
import urllib.request

__all__ = ["Imbutus", "save_key", "config_path"]
__version__ = "0.1.0"


def config_path():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "imbutus", "config.json")


def save_key(api_key):
    p = config_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump({"api_key": api_key}, f, indent=2)
        f.write("\n")
    return p


def _saved_key():
    try:
        with open(config_path()) as f:
            return json.load(f).get("api_key", "")
    except Exception:
        return ""


class Imbutus:
    def __init__(self, api_key=None, base_url=None):
        self.api_key = api_key or os.environ.get("IMBUTUS_API_KEY") or _saved_key()
        self.base_url = (base_url or os.environ.get("IMBUTUS_API_BASE") or "https://imbutus.com").rstrip("/")

    def _request(self, method, path, body=None, auth=True):
        headers = {"content-type": "application/json"}
        if auth and self.api_key:
            headers["authorization"] = "Bearer " + self.api_key
        data = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(self.base_url + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req) as res:
                text = res.read().decode()
        except urllib.error.HTTPError as e:
            text = e.read().decode()
            raise RuntimeError("imbutus HTTP %d: %s" % (e.code, text[:300]))
        try:
            return json.loads(text)
        except ValueError:
            return text

    def models(self):
        return self._request("GET", "/v1/models")

    def chat(self, messages, model="imbutus/deepseek-v4.1-flash-slow-1214-abliterated", **kwargs):
        if not self.api_key:
            raise RuntimeError("no API key: set IMBUTUS_API_KEY or run `imbutus login <key>`")
        if isinstance(messages, str):
            messages = [{"role": "user", "content": messages}]
        body = {"model": model, "messages": messages}
        body.update(kwargs)
        return self._request("POST", "/v1/chat/completions", body)
