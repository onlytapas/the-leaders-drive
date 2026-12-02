"""The path data is complete, well formed and written for any reader, in any year."""

import re

SPOTIFY_ID = re.compile(r"^[A-Za-z0-9]{22}$")
YOUTUBE_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
DURATION = re.compile(r"^(?:\d{1,2}:[0-5]\d|\d{1,2}:[0-5]\d:[0-5]\d)$")
ITEM_FIELDS = {"type", "id", "title", "show", "speaker", "duration", "why"}

# The path is evergreen and domain-neutral: no calendar, no weeks, no single profession.
TIME_BOUND = re.compile(
    r"\b(week|weeks|weekly|month|months|january|february|march|april|june|july|august|"
    r"september|october|november|december|20\d\d)\b",
    re.I,
)


def _texts(path_data):
    for chapter in path_data["chapters"]:
        yield chapter["label"], chapter["title"], chapter["highlight"], chapter["summary"]
        for step in chapter["steps"]:
            yield step["title"], step["summary"], *step["actions"]
    for quote in path_data["quotes"]:
        yield quote["theme"], quote["question"], quote["highlight"]


def test_chapters_and_steps_are_complete(path_data):
    chapters = path_data["chapters"]
    assert chapters, "no chapters"
    assert [c["label"] for c in chapters] == [f"Chapter {i}" for i in range(1, len(chapters) + 1)]
    assert len({c["id"] for c in chapters}) == len(chapters), "chapter ids must be unique"
    for chapter in chapters:
        assert chapter["title"] and chapter["highlight"] and chapter["summary"], chapter["id"]
        assert chapter["steps"], f"{chapter['id']} has no steps"
        for step in chapter["steps"]:
            assert step["items"], f"{step['title']} has nothing to listen to"
            assert len(step["actions"]) >= 1, f"{step['title']} has nothing to try"


def test_items_are_well_formed(all_items):
    for item in all_items:
        assert set(item) == ITEM_FIELDS, item.get("title")
        pattern = {"spotify": SPOTIFY_ID, "youtube": YOUTUBE_ID}.get(item["type"])
        assert pattern, f"unknown type {item['type']!r}"
        assert pattern.match(item["id"]), f"bad {item['type']} id for {item['title']!r}"
        assert DURATION.match(item["duration"]), f"bad duration for {item['title']!r}"


def test_no_episode_is_repeated(all_items):
    ids = [item["id"] for item in all_items]
    assert len(ids) == len(set(ids)), "an episode appears twice"


def test_path_starts_small(path_data):
    """The very first pick is the shortest listen on the path: baby steps first."""
    first = path_data["chapters"][0]["steps"][0]["items"][0]
    duration = int(first["duration"].split(":")[0])
    assert duration <= 10, "the path should open with a short, easy listen"


def test_copy_is_evergreen(path_data):
    hits = [text for group in _texts(path_data) for text in group if TIME_BOUND.search(text)]
    assert not hits, hits


def test_no_semicolons_in_copy(path_data):
    hits = [text for group in _texts(path_data) for text in group if ";" in text]
    assert not hits, hits


def test_bold_markers_are_balanced(path_data):
    for chapter in path_data["chapters"]:
        for step in chapter["steps"]:
            for action in step["actions"]:
                assert action.count("**") % 2 == 0, action


def test_quotes_are_attributed(path_data):
    for quote in path_data["quotes"]:
        assert quote["quote"] and quote["author"], quote["theme"]
