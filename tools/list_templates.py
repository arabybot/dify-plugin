import json
from collections.abc import Generator
from typing import Any
from urllib.parse import quote

from arabybot_client import call, text
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage


class ListTemplatesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        sender = text(tool_parameters, "from")
        found = call(self.runtime.credentials, "GET", "/templates" + (f"?from={quote(sender, safe='')}" if sender else ""))
        yield self.create_json_message(found)
        yield self.create_text_message(json.dumps(found, ensure_ascii=False))
