"""Check every source URL in research/*.json. Run: python check_links.py"""
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RESEARCH = Path(__file__).parent / "research"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"


def urls():
    found = {}
    def walk(o, where):
        if isinstance(o, dict):
            if "url" in o and isinstance(o["url"], str):
                found.setdefault(o["url"], where)
            for v in o.values():
                walk(v, where)
        elif isinstance(o, list):
            for v in o:
                walk(v, where)
    for p in sorted(RESEARCH.rglob("*.json")):
        walk(json.loads(p.read_text(encoding="utf-8")), p.stem)
    return found


def check(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return url, r.status, r.geturl()
    except urllib.error.HTTPError as ex:
        return url, ex.code, ""
    except Exception as ex:  # noqa: BLE001
        return url, type(ex).__name__, ""


if __name__ == "__main__":
    found = urls()
    with ThreadPoolExecutor(12) as pool:
        results = list(pool.map(check, found))
    bad = [(u, s, f) for u, s, f in results if s != 200]
    print(f"{len(found)} urls, {len(found) - len(bad)} OK")
    for u, s, f in bad:
        print(f"[{found[u]}] {s}  {u}")
