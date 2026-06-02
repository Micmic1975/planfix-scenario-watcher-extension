#!/usr/bin/env python3
"""Native Messaging host for Planfix Scenario Watcher.

The host accepts a single Native Messaging JSON message, validates that it is a
Planfix scenario save event, appends it to the local JSONL queue, and returns a
small JSON response. It never talks to Planfix and never stores page contents.
"""

from __future__ import annotations

import json
import os
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse


APPDATA_FOLDER = "Planfix Field Exporter"
QUEUE_FILENAME = "pending_scenario_updates.jsonl"


class HostError(Exception):
    """User-facing host error."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def queue_path() -> Path:
    appdata = os.environ.get("APPDATA")
    if appdata:
        return Path(appdata) / APPDATA_FOLDER / QUEUE_FILENAME
    return Path.home() / ".planfix-field-exporter" / QUEUE_FILENAME


def read_native_message() -> dict[str, Any]:
    raw_length = sys.stdin.buffer.read(4)
    if not raw_length:
        raise HostError("empty_message", "Сообщение Native Messaging пустое.")
    if len(raw_length) != 4:
        raise HostError("invalid_length", "Не удалось прочитать длину сообщения.")

    message_length = struct.unpack("<I", raw_length)[0]
    if message_length <= 0:
        raise HostError("invalid_length", "Длина сообщения должна быть больше нуля.")
    if message_length > 1024 * 1024:
        raise HostError("message_too_large", "Сообщение слишком большое.")

    raw_message = sys.stdin.buffer.read(message_length)
    if len(raw_message) != message_length:
        raise HostError("truncated_message", "Сообщение прочитано не полностью.")

    try:
        data = json.loads(raw_message.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise HostError("invalid_json", "Сообщение должно быть JSON в UTF-8.") from error

    if not isinstance(data, dict):
        raise HostError("invalid_json", "Сообщение должно быть JSON-объектом.")
    return data


def write_native_message(message: dict[str, Any]) -> None:
    encoded = json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    sys.stdout.buffer.write(struct.pack("<I", len(encoded)))
    sys.stdout.buffer.write(encoded)
    sys.stdout.buffer.flush()


def validate_scenario_url(url: str) -> dict[str, str]:
    parsed = urlparse(str(url).strip())
    query = parse_qs(parsed.query)
    hostname = (parsed.hostname or "").lower()
    action = (query.get("action") or [""])[0]
    process_id = (query.get("id") or [""])[0]
    process_type = (query.get("type") or ["0"])[0]
    trigger_id = (query.get("triggerid") or [""])[0]

    if parsed.scheme != "https":
        raise HostError("invalid_url", "URL сценария должен использовать https.")
    if not hostname.endswith(".planfix.ru"):
        raise HostError("invalid_url", "URL должен относиться к поддомену planfix.ru.")
    if action != "triggers" or not process_id or not trigger_id:
        raise HostError(
            "invalid_url",
            "URL сценария должен содержать action=triggers, id и triggerid.",
        )

    return {
        "url": parsed.geturl(),
        "account": hostname.removesuffix(".planfix.ru"),
        "processId": process_id,
        "processType": process_type,
        "triggerId": trigger_id,
    }


def normalized_event(message: dict[str, Any]) -> dict[str, Any]:
    if message.get("action") != "scenario_saved":
        raise HostError("unsupported_action", "Поддерживается только action=scenario_saved.")

    scenario = validate_scenario_url(str(message.get("url") or ""))
    detected_at = str(message.get("detectedAt") or "").strip()
    if not detected_at:
        detected_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

    return {
        "action": "scenario_saved",
        "url": scenario["url"],
        "account": str(message.get("account") or scenario["account"]),
        "detectedAt": detected_at,
        "processId": scenario["processId"],
        "processType": scenario["processType"],
        "triggerId": scenario["triggerId"],
        "source": "browser_extension",
    }


def queued_urls(path: Path) -> set[str]:
    if not path.exists():
        return set()

    urls: set[str] = set()
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(item, dict) and isinstance(item.get("url"), str):
                urls.add(item["url"])
    return urls


def append_queue_event(event: dict[str, Any], path: Path | None = None) -> bool:
    target = path or queue_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    if event["url"] in queued_urls(target):
        return False
    with target.open("a", encoding="utf-8", newline="\n") as file:
        file.write(json.dumps(event, ensure_ascii=False, separators=(",", ":")))
        file.write("\n")
    return True


def handle_message(message: dict[str, Any]) -> dict[str, Any]:
    event = normalized_event(message)
    added = append_queue_event(event)
    return {
        "ok": True,
        "queued": True,
        "deduplicated": not added,
        "queuePath": str(queue_path()),
    }


def main() -> int:
    try:
        response = handle_message(read_native_message())
    except HostError as error:
        response = {"ok": False, "error": error.code, "message": str(error)}
    except Exception as error:
        response = {"ok": False, "error": "internal_error", "message": str(error)}

    write_native_message(response)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
