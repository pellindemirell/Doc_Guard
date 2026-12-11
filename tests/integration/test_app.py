from streamlit.testing.v1 import AppTest
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "app.py"


def test_demo_starts_without_uploader_and_has_no_exceptions(monkeypatch):
    monkeypatch.delenv("DOCGUARD_MODE",raising=False)
    app = AppTest.from_file(APP).run()
    assert not app.exception
    assert any("Demo" in element.proto.body for element in app.get("html"))
    assert not app.get("file_uploader")


def test_docguard_mode_controls_the_uploader(monkeypatch):
    monkeypatch.setenv("DOCGUARD_MODE","local")
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert not app.exception and app.get("file_uploader")
    monkeypatch.setenv("DOCGUARD_MODE","demo")
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert not app.exception and not app.get("file_uploader")


def test_unknown_mode_stays_demo(monkeypatch):
    monkeypatch.setenv("DOCGUARD_MODE","unexpected")
    app = AppTest.from_file(APP).run()
    assert not app.exception and not app.get("file_uploader")


def test_clear_remounts_local_inputs_empty(monkeypatch):
    # Deleting widget state alone left the uploader's file chip in the browser.
    monkeypatch.setenv("DOCGUARD_MODE","local")
    app = AppTest.from_file(APP, default_timeout=30).run()
    first = app.get("file_uploader")[0].proto.id
    assert first.endswith("-local_upload_0") and app.selectbox[0].key == "sample_choice_0"
    next(button for button in app.button if button.label == "Temizle").click().run()
    assert not app.exception
    second = app.get("file_uploader")[0].proto.id
    assert second != first and second.endswith("-local_upload_1")
    assert app.selectbox[0].key == "sample_choice_1" and app.selectbox[0].value is None
    assert "document" not in app.session_state


def test_toolbar_hides_developer_options():
    config = tomllib.loads((ROOT / ".streamlit/config.toml").read_text(encoding="utf-8"))
    assert config["client"]["toolbarMode"] == "viewer"
