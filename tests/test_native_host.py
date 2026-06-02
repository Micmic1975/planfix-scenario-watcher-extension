import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
NATIVE_HOST_DIR = ROOT_DIR / "native_host"
sys.path.insert(0, str(NATIVE_HOST_DIR))

from planfix_scenario_watcher_host import (  # noqa: E402
    HostError,
    append_queue_event,
    normalized_event,
    queued_urls,
    validate_scenario_url,
)


class NativeHostTest(unittest.TestCase):
    def test_validate_scenario_url_accepts_planfix_trigger_url(self):
        result = validate_scenario_url(
            "https://engineering.planfix.ru/?action=triggers&id=67818&type=0&triggerid=14392"
        )

        self.assertEqual(result["account"], "engineering")
        self.assertEqual(result["processId"], "67818")
        self.assertEqual(result["processType"], "0")
        self.assertEqual(result["triggerId"], "14392")

    def test_validate_scenario_url_rejects_non_planfix_url(self):
        with self.assertRaises(HostError):
            validate_scenario_url(
                "https://example.com/?action=triggers&id=67818&type=0&triggerid=14392"
            )

    def test_normalized_event_keeps_only_safe_fields(self):
        event = normalized_event(
            {
                "action": "scenario_saved",
                "url": "https://engineering.planfix.ru/?action=triggers&id=67818&type=0&triggerid=14392",
                "cookie": "secret",
                "html": "<html></html>",
            }
        )

        self.assertEqual(event["action"], "scenario_saved")
        self.assertEqual(event["account"], "engineering")
        self.assertNotIn("cookie", event)
        self.assertNotIn("html", event)

    def test_append_queue_event_deduplicates_by_url(self):
        event = normalized_event(
            {
                "action": "scenario_saved",
                "url": "https://engineering.planfix.ru/?action=triggers&id=67818&type=0&triggerid=14392",
            }
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            queue_file = Path(temp_dir) / "pending_scenario_updates.jsonl"

            self.assertTrue(append_queue_event(event, queue_file))
            self.assertFalse(append_queue_event(event, queue_file))

            lines = queue_file.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(json.loads(lines[0])["url"], event["url"])
            self.assertEqual(queued_urls(queue_file), {event["url"]})


if __name__ == "__main__":
    unittest.main()
