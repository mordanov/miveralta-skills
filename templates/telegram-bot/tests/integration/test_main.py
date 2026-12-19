import pytest

from app.config import get_settings
from app.main import build_application

pytestmark = pytest.mark.integration


def test_application_wiring() -> None:
    application = build_application(get_settings())
    handlers = [h for group in application.handlers.values() for h in group]
    assert len(handlers) == 3  # start, language, language callback
    assert application.error_handlers
    assert application.job_queue is not None
