"""Check that every episode in the path still opens the episode it names (needs internet).

Run by hand before publishing changes to the path:  python3 scripts/check_links.py
It is not part of the test suite, so the tests stay fast and work offline.
"""

import html
import json
import re
import sys
import urllib.request
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "docs" / "assets" / "data" / "path.json"
USER_AGENT = "Mozilla/5.0 (link-check)"


def items(data):
    for chapter in data["chapters"]:
        for step in chapter["steps"]:
            yield from step["items"]
    yield from data["night"]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8", errors="ignore")


def check(item):
    if item["type"] == "spotify":
        page = fetch(f"https://open.spotify.com/episode/{item['id']}")
        title = re.search(r"<title>(.*?)</title>", page, re.S)
        seconds = re.search(r'music:duration" content="(\d+)"', page)
        found = html.unescape(title.group(1)) if title else ""
        if seconds:
            hours, rest = divmod(int(seconds.group(1)), 3600)
            minutes, secs = divmod(rest, 60)
            found += f"  [{hours}:{minutes:02d}:{secs:02d}]" if hours else f"  [{minutes}:{secs:02d}]"
        return found
    oembed = f"https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={item['id']}"
    return json.loads(fetch(oembed))["title"]


def main():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    failures = 0
    for item in items(data):
        try:
            print(f"ok    {item['duration']:>6}  {item['title']}\n      -> {check(item)}")
        except Exception as error:  # report every failure, keep checking the rest
            failures += 1
            print(f"FAIL  {item['title']}: {error}")
    print(f"\n{failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
