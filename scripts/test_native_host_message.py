#!/usr/bin/env python3
"""Send a test Native Messaging frame to the local host.

By default the script redirects APPDATA to a temporary directory, so the real
Planfix Field Exporter queue is not touched. Use --real-queue only when you
intentionally want to append the test URL to the real queue.
"""

from __future__ import annotations

import argparse
import json
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
HOST_SCRIPT = ROOT_DIR / "native_host" / "planfix_scenario_watcher_host.py"
QUEUE_RELATIVE_PATH = Path("Planfix Field Exporter") / "pending_scenario_updates.jsonl"
DEFAULT_URL = "https://engineering.planfix.ru/?action=triggers&id=67818&type=0&triggerid=14392"


def encode_native_message(message: dict) -> bytes:
    body = json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return struct.pack("<I", len(body)) + body


def decode_native_message(data: bytes) -> dict:
    if len(data) < 4:
        raise RuntimeError("Native-host did not return a framed response.")
    length = struct.unpack("<I", data[:4])[0]
    body = data[4:4 + length]
    if len(body) != length:
        raise RuntimeError("Native-host response is truncated.")
    return json.loads(body.decode("utf-8"))


def run_host(message: dict, appdata_dir: Path | None) -> tuple[dict, Path]:
    env = os.environ.copy()
    if appdata_dir is not None:
        env["APPDATA"] = str(appdata_dir)
        queue_path = appdata_dir / QUEUE_RELATIVE_PATH
    else:
        queue_path = Path(env["APPDATA"]) / QUEUE_RELATIVE_PATH

    process = subprocess.run(
        [sys.executable, str(HOST_SCRIPT)],
        input=encode_native_message(message),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        check=False,
    )

    if process.stderr:
        print(process.stderr.decode("utf-8", errors="replace"), file=sys.stderr)
    if process.returncode != 0:
        raise RuntimeError(f"Native-host exited with code {process.returncode}.")

    return decode_native_message(process.stdout), queue_path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--account", default="engineering")
    parser.add_argument(
        "--real-queue",
        action="store_true",
        help="Write to the real %%APPDATA%% queue instead of a temporary queue.",
    )
    args = parser.parse_args()

    message = {
        "action": "scenario_saved",
        "url": args.url,
        "account": args.account,
        "detectedAt": "2026-06-02T21:00:00+03:00",
    }

    if args.real_queue:
        response, queue_path = run_host(message, None)
        temp_dir = None
    else:
        temp_context = tempfile.TemporaryDirectory()
        temp_dir = temp_context.__enter__()
        response, queue_path = run_host(message, Path(temp_dir))

    print("Response:")
    print(json.dumps(response, ensure_ascii=False, indent=2))
    print()
    print(f"Queue path: {queue_path}")

    if queue_path.exists():
        print("Queue content:")
        print(queue_path.read_text(encoding="utf-8").strip())
    else:
        print("Queue file was not created.")

    if not args.real_queue and temp_dir is not None:
        print()
        print("Temporary queue mode: real APPDATA queue was not touched.")

    return 0 if response.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
