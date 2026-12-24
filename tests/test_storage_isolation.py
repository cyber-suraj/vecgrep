"""Regression tests for keeping test state separate from the developer's home."""

from __future__ import annotations

import json

import pytest

from vecgrep import migrate, server


@pytest.mark.parametrize("iteration", [1, 2])
def test_test_storage_isolated_per_case(tmp_path, iteration):
    """Storage and watcher state stay in a fresh directory for every test."""
    home = server.VECGREP_HOME
    assert home.name == ".vecgrep"
    assert home.parent.parent == tmp_path.parent
    assert home.parent != tmp_path
    assert migrate.VECGREP_HOME == home
    assert server._WATCH_STATE_FILE == home / "watched.json"
    assert not home.exists()
    assert not server._OBSERVER_REGISTRY

    project = tmp_path / f"project-{iteration}"
    project.mkdir()
    server._ensure_watcher(project, [])
    assert json.loads(server._WATCH_STATE_FILE.read_text()) == [str(project)]
    # The shared fixture must stop this observer, even if a test fails.
