"""Tests for parsing QR contents without including real credentials."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("pairing", Path(__file__).parents[1] / "custom_components/midnightbeam/pairing.py")
pairing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pairing)


class PairingLinkTests(unittest.TestCase):
    def test_documented_qr_link(self):
        self.assertEqual(pairing.parse_pairing_link("http://tv.example.invalid:8765/#k=example-key"), ("tv.example.invalid", 8765, "example-key"))

    def test_invalid_links_are_rejected(self):
        for value in ("https://tv.example.invalid/#k=abc", "http://user:pass@tv.example.invalid/#k=abc", "http://tv.example.invalid/other#k=abc", "http://tv.example.invalid/#k=one&k=two", "http://tv.example.invalid/#other=x"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                pairing.parse_pairing_link(value)
