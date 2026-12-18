"""API contract checks without requiring a Home Assistant installation."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("midnightbeam_api", Path(__file__).parents[1] / "custom_components/midnightbeam/api.py")
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)


class Response:
    def __init__(self, status, data):
        self.status, self.data = status, data
    async def __aenter__(self): return self
    async def __aexit__(self, *args): pass
    def raise_for_status(self): pass
    async def json(self, **kwargs): return self.data


class Session:
    def __init__(self, status=200, data=None):
        self.status, self.data, self.calls = status, data, []
    def request(self, method, url, **kwargs):
        self.calls.append((method, str(url), kwargs))
        return Response(self.status, self.data)
    def post(self, url, **kwargs):
        return self.request("POST", url, **kwargs)


class ApiTests(unittest.IsolatedAsyncioTestCase):
    async def test_state_and_auth_header(self):
        session = Session(data={"on": True, "bright": 60, "red": 2, "temp": 3000})
        client = api.MidnightBeamAPI(session, "tv.example.invalid", 8765, "example-key")
        self.assertEqual((await client.state())["bright"], 60)
        method, url, args = session.calls[0]
        self.assertEqual((method, url), ("GET", "http://tv.example.invalid:8765/api/state"))
        self.assertEqual(args["headers"]["X-Key"], "example-key")
        self.assertFalse(args["allow_redirects"])

    async def test_partial_preset_is_sent_to_selected_device(self):
        one, two = Session(data={}), Session(data={})
        a = api.MidnightBeamAPI(one, "first.example.invalid", 8765, "one")
        b = api.MidnightBeamAPI(two, "second.example.invalid", 8765, "two")
        await b.set({"on": True, "bright": 25, "red": 35, "temp": 1800})
        self.assertEqual(one.calls, [])
        self.assertEqual(two.calls[0][1], "http://second.example.invalid:8765/api/set")
        self.assertEqual(two.calls[0][2]["json"]["bright"], 25)

    async def test_rejects_bad_key_and_invalid_response(self):
        with self.assertRaises(api.MidnightBeamAuthError):
            await api.MidnightBeamAPI(Session(401), "tv.example.invalid", 8765, "bad").state()
        with self.assertRaises(api.MidnightBeamError):
            await api.MidnightBeamAPI(Session(data={}), "tv.example.invalid", 8765, "key").state()

    async def test_redirect_is_rejected(self):
        with self.assertRaises(api.MidnightBeamError):
            await api.MidnightBeamAPI(Session(302), "tv.example.invalid", 8765, "key").state()

    async def test_pin_exchange(self):
        session = Session(data={"k": "example-key"})
        client = api.MidnightBeamAPI(session, "tv.example.invalid", 8765, "")
        self.assertEqual(await client.pair("0123"), "example-key")
        self.assertEqual(session.calls[0][2]["json"], {"pin": "0123"})
        self.assertFalse(session.calls[0][2]["allow_redirects"])
        self.assertNotIn("headers", session.calls[0][2])

    async def test_pairing_failure_does_not_retry(self):
        session = Session(403, {"error": "locked"})
        with self.assertRaises(api.MidnightBeamPairingError) as error:
            await api.MidnightBeamAPI(session, "tv.example.invalid", 8765, "").pair("9999")
        self.assertEqual(error.exception.reason, "locked")
        self.assertEqual(len(session.calls), 1)
