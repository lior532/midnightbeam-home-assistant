"""Test the callback without loading Home Assistant."""
import importlib.util
from pathlib import Path
import sys
import types
import unittest

BASE = Path(__file__).parents[1] / 'custom_components' / 'midnightbeam'
package = types.ModuleType('test_midnightbeam')
package.__path__ = [str(BASE)]
sys.modules['test_midnightbeam'] = package
ha = types.ModuleType('homeassistant')
components = types.ModuleType('homeassistant.components')
http = types.ModuleType('homeassistant.components.http')
http.KEY_HASS = 'hass'
http.HomeAssistantView = type('HomeAssistantView', (), {})
sys.modules.update({'homeassistant': ha, 'homeassistant.components': components, 'homeassistant.components.http': http})
spec = importlib.util.spec_from_file_location('test_midnightbeam.qr_view', BASE / 'qr_view.py')
view = importlib.util.module_from_spec(spec)
spec.loader.exec_module(view)
from test_midnightbeam.scan_session import ScanSessions


class Flow:
    def __init__(self): self.calls = []
    async def async_configure(self, flow_id, data): self.calls.append((flow_id, data))


class Request:
    def __init__(self, hass, data, site='same-origin', length=200):
        self.app = {'hass': hass}
        self.headers = {'Sec-Fetch-Site': site}
        self.content_length = length
        self.data = data
    async def json(self): return self.data


class CallbackTests(unittest.IsolatedAsyncioTestCase):
    async def test_valid_scan_is_accepted_only_once(self):
        sessions, flow = ScanSessions(), Flow()
        hass = types.SimpleNamespace(data={'midnightbeam': {'scan_sessions': sessions}}, config_entries=types.SimpleNamespace(flow=flow))
        token = sessions.issue('test-flow')
        data = {'token': token, 'link': 'http://tv.example.invalid/#k=example-key'}
        callback = view.MidnightBeamScanView()
        self.assertEqual((await callback.post(Request(hass, data))).status, 200)
        self.assertEqual(flow.calls[0][0], 'test-flow')
        self.assertEqual((await callback.post(Request(hass, data))).status, 403)

    async def test_cross_origin_and_invalid_link_are_rejected(self):
        sessions, flow = ScanSessions(), Flow()
        hass = types.SimpleNamespace(data={'midnightbeam': {'scan_sessions': sessions}}, config_entries=types.SimpleNamespace(flow=flow))
        token = sessions.issue('test-flow')
        callback = view.MidnightBeamScanView()
        good = {'token': token, 'link': 'http://tv.example.invalid/#k=example-key'}
        self.assertEqual((await callback.post(Request(hass, good, site='cross-site'))).status, 403)
        self.assertEqual((await callback.post(Request(hass, {'token': token, 'link': 'not-a-link'}))).status, 400)
        self.assertEqual(flow.calls, [])
