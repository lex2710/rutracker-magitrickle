import re
from pathlib import Path
from urllib.request import urlopen

BASE = "https://raw.githubusercontent.com/v2fly/domain-list-community/master/data/"
ROOT = Path(__file__).resolve().parents[1]
VALID = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z0-9-]+", re.I)
seen = set()
domains = set()

def parse(text):
    for line in text.splitlines():
        parts = line.split("#", 1)[0].split()
        if not parts:
            continue
        token = parts[0]
        if token.startswith("include:"):
            load(token[8:])
        else:
            token = re.sub(r"^(full|domain):", "", token).lower()
            if VALID.fullmatch(token):
                domains.add(token)

def load(name):
    if name in seen:
        return
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
        raise ValueError(name)
    seen.add(name)
    with urlopen(BASE + name, timeout=30) as response:
        parse(response.read().decode("utf-8"))

load("rutracker")
if len(domains) < 5:
    raise RuntimeError("Upstream list unexpectedly small")
parse((ROOT / "domains.txt").read_text())
target = ROOT / "RuTracker.mtrickle"
tmp = target.with_suffix(".tmp")
tmp.write_text("\n".join(sorted(domains)) + "\n")
tmp.replace(target)
print(f"{len(domains)} domains")
