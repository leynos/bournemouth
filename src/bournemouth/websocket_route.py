"""Give Falcon's router a responder for a ``falcon-pachinko`` route.

``falcon-pachinko`` only records WebSocket routes, so without this the path
answers 404.
"""

from __future__ import annotations

import logging
import typing

if typing.TYPE_CHECKING:  # pragma: no cover - for type checking only
    import collections.abc as cabc

    from falcon import asgi

_logger = logging.getLogger(__name__)


class WebSocketResponder(typing.Protocol):
    """A resource that serves one accepted WebSocket."""

    async def on_websocket(self, req: asgi.Request, ws: asgi.WebSocket) -> None:
        """Serve the connection until it closes."""


class PerConnectionWebSocket:
    """Serve a WebSocket route with one resource per connection."""

    def __init__(self, factory: cabc.Callable[[], WebSocketResponder]) -> None:
        """Remember how to build a connection's resource."""
        self._factory = factory

    async def on_websocket(self, req: asgi.Request, ws: asgi.WebSocket) -> None:
        """Hand the connection to a resource of its own."""
        _logger.debug("operation=websocket_connect path=%s", req.path)
        await self._factory().on_websocket(req, ws)
