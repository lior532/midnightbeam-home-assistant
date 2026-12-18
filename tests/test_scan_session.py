"""Check scanner capabilities expire and cannot be replayed."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("scan_session", Path(__file__).parents[1] / "custom_components/midnightbeam/scan_session.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ScanSessionTests(unittest.TestCase):
    def test_capability_is_one_use_and_bound_to_flow(self):
        sessions = module.ScanSessions()
        token = sessions.issue("test-flow")
        self.assertNotEqual(token, sessions.issue("other-flow"))
        self.assertEqual(sessions.consume(token), "test-flow")
        self.assertIsNone(sessions.consume(token))

    def test_capability_expires(self):
        sessions = module.ScanSessions()
        with patch.object(module.time, "monotonic", return_value=10):
            token = sessions.issue("test-flow")
        with patch.object(module.time, "monotonic", return_value=311):
            self.assertIsNone(sessions.consume(token))

    def test_unknown_and_invalid_capabilities_fail(self):
        sessions = module.ScanSessions()
        self.assertIsNone(sessions.consume("unknown"))
        self.assertIsNone(sessions.consume(None))
        self.assertIsNone(sessions.consume("x" * 129))

    def test_new_capability_revokes_previous_one_for_same_flow(self):
        sessions = module.ScanSessions()
        old = sessions.issue("test-flow")
        new = sessions.issue("test-flow")
        self.assertIsNone(sessions.consume(old))
        self.assertEqual(sessions.consume(new), "test-flow")
