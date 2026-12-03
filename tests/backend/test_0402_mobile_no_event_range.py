"""0.47.3: mobile Von–Bis-Darstellung und Release-Vertrag."""

from tests.backend.release_contract import EXPECTED_RELEASE_VERSION, EXPECTED_STABLE_VERSION
from pathlib import Path

from app import __version__ as PACKAGE_VERSION
from app import main, source_helper
from app.ui_shell import _shell_markup


def test_0402_version_contract():
    assert PACKAGE_VERSION == EXPECTED_RELEASE_VERSION
    assert main.APP_VERSION == PACKAGE_VERSION
    assert main.DEPLOYMENT_VERSION == PACKAGE_VERSION
    assert source_helper.app.version == PACKAGE_VERSION
    assert source_helper.healthz()["version"] == PACKAGE_VERSION
    assert f'{EXPECTED_STABLE_VERSION}' in Path("compose.example.yaml").read_text(encoding="utf-8")
    assert f'Version <span data-bk-version>{EXPECTED_RELEASE_VERSION}</span>' in _shell_markup("workspace", "captures")


def test_0402_mobile_no_event_range_has_one_heading_and_two_full_rows():
    for path in ("app/workspace_ui.py", "app/events_ui.py"):
        source = Path(path).read_text(encoding="utf-8")
        assert "no-event-mobile-range-title" in source
        assert "Von–Bis" in source
        assert "no-event-end-date-mirror" in source
        assert "data-segment-end-day-display" in source
        assert "data-segment-end-month-year-display" in source
        assert 'aria-label="Von"' in source
        assert 'aria-label="Bis"' in source
        assert ".no-event-segment-fields .no-event-desktop-caption" in source
        assert "grid-row:2;" in source
        assert "grid-row:3;" in source


def test_0402_readme_declares_latest_update_channel():
    source = Path("README.md").read_text(encoding="utf-8")
    assert f"**Stable version:** {EXPECTED_STABLE_VERSION}" in source
    assert f"ghcr.io/heller-adrian/bibliothekar:{EXPECTED_STABLE_VERSION}" in source
    assert "Deploy the Custom App" in source
    assert "ghcr.io/heller-adrian/bibliothekar:latest" in source
    assert "latest" in source
