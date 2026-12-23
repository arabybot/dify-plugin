from collections.abc import Generator
from typing import Any

from arabybot_client import phone, text
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage


class CheckPhoneNumberTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        found = phone(text(tool_parameters, "number", True), text(tool_parameters, "country"))
        yield self.create_json_message(found)
        if not found.get("valid"):
            yield self.create_text_message("This is not a valid phone number.")
            return
        country = (found.get("country") or {}).get("name")
        network = f", {found['network']}" if found.get("network") else ""
        yield self.create_text_message(f"{found.get('international')}: valid {found.get('type')} number, {country}{network}.")
