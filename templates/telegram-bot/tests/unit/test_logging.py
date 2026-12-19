import pytest

from app.logging import redact

pytestmark = pytest.mark.unit


def test_bot_token_in_url_is_redacted() -> None:
    text = "POST https://api.telegram.org/bot123456:ABC-def/getUpdates"
    assert "ABC-def" not in redact(text)


def test_secret_keys_are_redacted() -> None:
    assert redact({"token": "x", "user_id": 1}) == {"token": "***", "user_id": 1}
