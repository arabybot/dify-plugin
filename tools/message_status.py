from collections.abc import Generator
from typing import Any
from urllib.parse import quote

from arabybot_client import call, text
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage


class MessageStatusTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        message_id = text(tool_parameters, "message_id", True)
        found = call(self.runtime.credentials, "GET", "/messages/" + quote(message_id, safe=""))
        yield self.create_json_message(found)
        error = found.get("error") if isinstance(found.get("error"), dict) else {}
        reason = f" Reason: {error.get('message') or error.get('meta_message')}" if error else ""
        yield self.create_text_message(f"Message {message_id}: {found.get('status')}.{reason}")
