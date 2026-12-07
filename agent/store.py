"""Tiny JSON state store: persists rolling baselines between runs."""
from __future__ import annotations

import json
from datetime import datetime, timezone

from .config import ALERTS_FILE, LATEST_FILE, STATE_FILE

ALERT_HISTORY_MAX = 100
ALERT_DEDUP_WINDOW_SECONDS = 3600  # 1 hour


def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, sort_keys=True), encoding="utf-8")


def save_latest(summary: dict) -> None:
    LATEST_FILE.parent.mkdir(parents=True, exist_ok=True)
    LATEST_FILE.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")


def load_latest() -> dict | None:
    if LATEST_FILE.exists():
        try:
            return json.loads(LATEST_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
    return None


def load_alerts() -> list:
    """Alert history (data/alerts.json), oldest first."""
    if ALERTS_FILE.exists():
        try:
            data = json.loads(ALERTS_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []
    return []


def _alert_key(alert: dict):
    """Identity of an alert for dedup: type + pool/token, not the text."""
    return (
        alert.get("type"),
        alert.get("address") or alert.get("token") or alert.get("pool"),
    )


def append_alerts(alerts, generated_at: str) -> None:
    """Append new alerts to the history (data/alerts.json).

    Dedupes: an alert for the same pool/token and type recorded within
    the last hour is skipped, so the history doesn't repeat the same
    pool every scan. Keeps the newest ALERT_HISTORY_MAX entries.
    """
    history = load_alerts()
    try:
        now = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        now = datetime.now(timezone.utc)
    recent_keys = set()
    for entry in history:
        try:
            ts = datetime.fromisoformat(
                entry.get("recorded_at", "").replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            continue
        if (now - ts).total_seconds() <= ALERT_DEDUP_WINDOW_SECONDS:
            recent_keys.add(_alert_key(entry))
    new_entries = []
    for a in alerts:
        if _alert_key(a) in recent_keys:
            continue
        entry = dict(a)
        entry["recorded_at"] = generated_at
        new_entries.append(entry)
        recent_keys.add(_alert_key(a))
    if not new_entries:
        return
    history.extend(new_entries)
    history = history[-ALERT_HISTORY_MAX:]
    ALERTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    ALERTS_FILE.write_text(
        json.dumps(history, indent=2, sort_keys=True), encoding="utf-8")
