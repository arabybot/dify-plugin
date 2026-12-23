from collections.abc import Generator
from typing import Any

from arabybot_client import call, text, values
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage


class SendTemplateTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        sent = call(self.runtime.credentials, "POST", "/messages/template", {
            "to": text(tool_parameters, "to", True),
            "template": text(tool_parameters, "template", True),
            "language": text(tool_parameters, "language"),
            "variables": values(tool_parameters.get("variables")),
            "header": text(tool_parameters, "header"),
            "buttons": values(tool_parameters.get("buttons")),
            "from": text(tool_parameters, "from"),
            "reference": text(tool_parameters, "reference"),
        })
        yield self.create_json_message(sent)
        again = " It had been sent before, so it was not sent again." if sent.get("duplicate") else ""
        yield self.create_text_message(f"WhatsApp {sent.get('status')} the message, id {sent.get('id')}.{again}")
