"""PulsePort monitoring engine; no third-party packages."""
import csv
import json
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

DATA = Path(__file__).with_name("monitor_data.json")

def validate_url(url):
    url = url.strip()
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("Enter a valid http:// or https:// URL.")
    if parts.username or parts.password:
        raise ValueError("URLs containing credentials are not supported.")
    return url

def check(url, timeout=8):
    start = time.perf_counter()
    status, code, detail = "DOWN", "", ""
    try:
        request = Request(validate_url(url), headers={"User-Agent": "PulsePort/1.0"})
        with urlopen(request, timeout=timeout) as response:
            code = response.status
            status = "UP" if 200 <= code < 300 else "DOWN"
            detail = response.reason
    except HTTPError as error:
        code, detail = error.code, str(error.reason)
    except (URLError, TimeoutError, OSError, ValueError) as error:
        detail = str(error)
    return {"time": datetime.now().isoformat(timespec="seconds"), "url": url,
            "status": status, "code": code, "ms": round((time.perf_counter()-start)*1000),
            "detail": detail}

def load(path=DATA):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data["endpoints"], data["history"]
    except (OSError, ValueError, KeyError, TypeError):
        return [], []

def save(endpoints, history, path=DATA):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps({"endpoints": endpoints, "history": history}, indent=2), encoding="utf-8")
    temp.replace(path)

def export_csv(history, path):
    fields = ["time", "url", "status", "code", "ms", "detail"]
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        # Protect spreadsheet users from formula injection.
        for entry in history:
            writer.writerow({k: "'" + v if isinstance(v, str) and v.startswith(("=", "+", "-", "@", "\t", "\r")) else v for k,v in entry.items()})
