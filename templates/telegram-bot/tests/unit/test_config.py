import pytest
from pydantic import ValidationError

from app.config import Settings

pytestmark = pytest.mark.unit


def test_empty_allowlist_means_deny_all(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ALLOWED_USER_IDS", "")
    assert Settings(_env_file=None).allowed_user_ids == []


def test_allowlist_parses_commas_and_spaces(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ALLOWED_USER_IDS", "1, 2 3")
    assert Settings(_env_file=None).allowed_user_ids == [1, 2, 3]


def test_token_is_required(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_unknown_default_language_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEFAULT_LANGUAGE", "xx")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)
