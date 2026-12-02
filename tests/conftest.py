"""Shared fixtures for the test suite."""

import json

import pytest

from tests.helpers import DATA_FILE


@pytest.fixture(scope="session")
def path_data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def all_items(path_data):
    steps = [step for chapter in path_data["chapters"] for step in chapter["steps"]]
    return [item for step in steps for item in step["items"]] + path_data["night"]
