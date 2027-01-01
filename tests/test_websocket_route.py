"""Tests for the per-connection WebSocket responder."""

import typing

import pytest

from bournemouth.websocket_route import PerConnectionWebSocket


class _Resource:
    """Record the connections it is asked to serve."""

    def __init__(self) -> None:
        """Start with no connections."""
        self.served: list[tuple[object, object]] = []

    async def on_websocket(self, req: object, ws: object) -> None:
        """Record the connection."""
        self.served.append((req, ws))


class _Request:
    """A request with only the path the responder logs."""

    path = "/ws/chat"


@pytest.mark.asyncio
async def test_each_connection_gets_a_resource_of_its_own() -> None:
    """The responder builds one resource for each connection and delegates."""
    built: list[_Resource] = []

    def factory() -> _Resource:
        """Build and remember a resource."""
        built.append(_Resource())
        return built[-1]

    responder = PerConnectionWebSocket(typing.cast("typing.Any", factory))
    request, first, second = _Request(), object(), object()
    for socket in (first, second):
        await responder.on_websocket(
            typing.cast("typing.Any", request), typing.cast("typing.Any", socket)
        )

    assert [r.served for r in built] == [[(request, first)], [(request, second)]], (
        "expected one resource per connection"
    )
