"""Heartbeat file for the container healthcheck. Written by a repeating job (D-60)."""

import os
import time
from pathlib import Path

from telegram.ext import ContextTypes

from app.config import get_settings
from app.types import App

INTERVAL_SECONDS = 30


def write_heartbeat(path: str) -> None:
    tmp = Path(f"{path}.tmp")
    tmp.write_text(str(int(time.time())), encoding="utf-8")
    os.replace(tmp, path)  # atomic


async def heartbeat(context: ContextTypes.DEFAULT_TYPE) -> None:
    write_heartbeat(get_settings().telegram_health_file)


def register(application: App) -> None:
    if application.job_queue is None:
        raise RuntimeError("install python-telegram-bot[job-queue]")
    application.job_queue.run_repeating(heartbeat, interval=INTERVAL_SECONDS, first=0)
