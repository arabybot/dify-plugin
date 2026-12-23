"""Runs every tool through the Dify SDK against a small server that stands in for ArabyBot."""

import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from dify_plugin import DifyPluginEnv
from dify_plugin.core.plugin_registration import PluginRegistration

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import arabybot_client as client  # noqa: E402
from dify_plugin.errors.tool import ToolProviderCredentialValidationError  # noqa: E402

from provider.arabybot import ArabyBotProvider  # noqa: E402
from tools.check_phone_number import CheckPhoneNumberTool  # noqa: E402
from tools.list_templates import ListTemplatesTool  # noqa: E402
from tools.message_status import MessageStatusTool  # noqa: E402
from tools.send_template import SendTemplateTool  # noqa: E402
from tools.send_text import SendTextTool  # noqa: E402

SEEN = []


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def answer(self, status, data, extra=None):
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        for name, value in (extra or {}).items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        SEEN.append((self.path, self.headers.get("Authorization"), None))
        if self.path.startswith("/phone"):
            return self.answer(200, {"valid": "010" in self.path, "type": "mobile", "country": {"name": "Egypt"},
                                     "international": "+20 10 12345678", "network": "Vodafone"})
        if self.headers.get("Authorization") != "Bearer abk_good":
            return self.answer(401, {"success": False, "error_code": "INVALID_KEY", "message_en": "The key is wrong."})
        if self.path == "/me":
            return self.answer(200, {"success": True})
        if self.path.startswith("/templates"):
            return self.answer(200, {"success": True, "templates": [{"name": "order_shipped"}]})
        if self.path == "/messages/513":
            return self.answer(200, {"success": True, "status": "failed", "error": {"message": "Not on WhatsApp"}})
        if self.path == "/messages/moved":
            return self.answer(302, b"", {"Location": "/me"})
        if self.path == "/messages/page":
            return self.answer(200, b"<html>")
        return self.answer(200, {"success": True, "status": "delivered"})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        SEEN.append((self.path, self.headers.get("Authorization"), body))
        if body.get("reference") == "unsure":
            return self.answer(202, {"success": False, "id": 77, "error_code": "UNCERTAIN"})
        if body.get("template") == "waiting":
            return self.answer(409, {"success": False, "error_code": "TEMPLATE_NOT_APPROVED", "message_en": "Still in review."})
        self.answer(200, {"success": True, "id": 512, "status": "accepted", "duplicate": body.get("reference") == "again"})


class PluginTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{cls.server.server_port}"
        client.SEND_API, client.PHONE_API = base, base + "/phone"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def run_tool(self, tool, parameters, key="abk_good"):
        SEEN.clear()
        messages = list(tool.from_credentials({"api_key": key}).invoke(parameters))
        return messages[0].message.json_object, messages[1].message.text

    def test_the_key_is_checked_without_sending(self):
        SEEN.clear()
        ArabyBotProvider().validate_credentials({"api_key": " abk_good "})
        self.assertEqual([s[0] for s in SEEN], ["/me"])
        for key in ("abk_bad", ""):
            with self.assertRaises(ToolProviderCredentialValidationError) as raised:
                ArabyBotProvider().validate_credentials({"api_key": key})
            self.assertNotIn("abk_", str(raised.exception))

    def test_send_template(self):
        data, said = self.run_tool(SendTemplateTool, {"to": "201012345678", "template": "order_shipped", "language": "ar",
                                                      "variables": '["\u0645\u0646\u0649", 1042]', "buttons": "1042", "from": None})
        self.assertEqual(SEEN[0][0], "/messages/template")
        self.assertEqual(SEEN[0][2], {"to": "201012345678", "template": "order_shipped", "language": "ar",
                                      "variables": ["\u0645\u0646\u0649", "1042"], "buttons": ["1042"]})
        self.assertEqual(data["id"], 512)
        self.assertIn("id 512", said)

    def test_named_variables_and_duplicates(self):
        _, said = self.run_tool(SendTemplateTool, {"to": "1", "template": "t", "variables": '{"name": "Mona"}', "reference": "again"})
        self.assertEqual(SEEN[0][2]["variables"], {"name": "Mona"})
        self.assertIn("not sent again", said)

    def test_send_text(self):
        self.run_tool(SendTextTool, {"to": "1", "text": 'He said "hi"\nBye', "reference": "r1"})
        self.assertEqual(SEEN[0][2], {"to": "1", "text": 'He said "hi"\nBye', "reference": "r1"})

    def test_refusals_and_the_unconfirmed_message(self):
        with self.assertRaisesRegex(client.ArabyBotError, r"Still in review. \(TEMPLATE_NOT_APPROVED\)"):
            self.run_tool(SendTemplateTool, {"to": "1", "template": "waiting"})
        with self.assertRaisesRegex(client.ArabyBotError, "do not send it again.*id 77"):
            self.run_tool(SendTextTool, {"to": "1", "text": "x", "reference": "unsure"})
        with self.assertRaisesRegex(client.ArabyBotError, "to is required"):
            self.run_tool(SendTextTool, {"text": "x"})
        self.assertEqual(SEEN, [])

    def test_status_and_templates(self):
        self.assertIn("delivered", self.run_tool(MessageStatusTool, {"message_id": "512"})[1])
        self.assertIn("Not on WhatsApp", self.run_tool(MessageStatusTool, {"message_id": "513"})[1])
        self.run_tool(MessageStatusTool, {"message_id": "../me?x"})
        self.assertEqual(SEEN[0][0], "/messages/..%2Fme%3Fx")
        self.assertIn("order_shipped", self.run_tool(ListTemplatesTool, {"from": "2010"})[1])
        self.assertEqual(SEEN[0][0], "/templates?from=2010")

    def test_a_redirect_is_not_followed_and_a_page_is_an_error(self):
        for path in ("moved", "page"):
            with self.assertRaisesRegex(client.ArabyBotError, "without JSON"):
                self.run_tool(MessageStatusTool, {"message_id": path})
            self.assertEqual(len(SEEN), 1)

    def test_the_number_check_sends_no_key(self):
        _, said = self.run_tool(CheckPhoneNumberTool, {"number": "01012345678", "country": "eg"})
        self.assertEqual(SEEN[0][1], None)
        self.assertIn("country=EG", SEEN[0][0])
        self.assertIn("Vodafone", said)
        self.assertIn("not a valid", self.run_tool(CheckPhoneNumberTool, {"number": "5"})[1])

    def test_the_sdk_loads_the_whole_plugin(self):
        """The same loading as in Dify: every yaml file is checked and every class is found."""
        before = os.getcwd()
        os.chdir(ROOT)
        try:
            loaded = PluginRegistration(DifyPluginEnv())
        finally:
            os.chdir(before)
        self.assertEqual(loaded.configuration.name, "arabybot")
        for name in "send_template send_text message_status list_templates check_phone_number".split():
            self.assertIsNotNone(loaded.get_tool_cls("arabybot", name), name)


if __name__ == "__main__":
    unittest.main()
