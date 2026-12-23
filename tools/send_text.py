from collections.abc import Generator
from typing import Any

from arabybot_client import call, text
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage


class SendTextTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        sent = call(self.runtime.credentials, "POST", "/messages/text", {
            "to": text(tool_parameters, "to", True),
            "text": text(tool_parameters, "text", True),
            "from": text(tool_parameters, "from"),
            "reference": text(tool_parameters, "reference"),
        })
        yield self.create_json_message(sent)
        again = " It had been sent before, so it was not sent again." if sent.get("duplicate") else ""
        yield self.create_text_message(f"WhatsApp {sent.get('status')} the message, id {sent.get('id')}.{again}")
