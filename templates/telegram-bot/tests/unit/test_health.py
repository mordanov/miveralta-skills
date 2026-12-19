from pathlib import Path

import pytest

from app.health import write_heartbeat

pytestmark = pytest.mark.unit


def test_heartbeat_file_is_written_atomically(tmp_path: Path) -> None:
    target = tmp_path / "hb"
    write_heartbeat(str(target))
    assert target.read_text().isdigit()
    assert not (tmp_path / "hb.tmp").exists()
