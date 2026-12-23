from typing import Any

from arabybot_client import ArabyBotError, call
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError


class ArabyBotProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """Reads the key's own details. Nothing is sent to anyone."""
        try:
            call(credentials, "GET", "/me")
        except ArabyBotError as err:
            raise ToolProviderCredentialValidationError(str(err)) from None
