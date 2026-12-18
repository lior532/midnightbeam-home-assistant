"""Validate scanner origins without accessing any real Home Assistant server."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("frontend_url", Path(__file__).parents[1] / "custom_components/midnightbeam/frontend_url.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class FrontendOriginTests(unittest.TestCase):
    def test_https_frontend_does_not_require_configured_external_url(self):
        self.assertEqual(module.https_frontend_origin("https://ha.example.invalid", "https://ha.example.invalid"), "https://ha.example.invalid")

    def test_rejects_untrusted_or_malformed_origins(self):
        for value, origin in (("http://ha.example.invalid", None), ("https://ha.example.invalid", "https://other.example.invalid"), ("https://name:password@ha.example.invalid", None), ("https://ha.example.invalid/path", None), ("https://ha.example.invalid#fragment", None), ("https://ha.example.invalid:0", None), (None, None)):
            with self.subTest(value=value, origin=origin):
                self.assertIsNone(module.https_frontend_origin(value, origin))
