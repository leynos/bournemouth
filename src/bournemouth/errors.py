"""Error-handling helpers for Falcon-based APIs."""

from __future__ import annotations

import logging
import typing
from http import HTTPStatus

if typing.TYPE_CHECKING:  # pragma: no cover
    from falcon import HTTPError
    from falcon.asgi import Request, Response, WebSocket

__all__ = ["handle_http_error", "handle_unexpected_error"]

_logger = logging.getLogger(__name__)
_WS_INTERNAL_ERROR = 1011


async def handle_http_error(
    req: Request,
    resp: Response | None,
    exc: HTTPError,
    params: dict[str, typing.Any],
) -> None:
    """Serialize :class:`falcon.HTTPError` exceptions as JSON.

    Falcon picks a handler by exception type alone, so WebSocket errors arrive
    here too, with no response.
    """
    if resp is None:
        _reject_websocket(req, exc)
    resp.status = exc.status
    resp.media = {"title": exc.title, "description": exc.description}


def _reject_websocket(req: Request, exc: HTTPError) -> typing.NoReturn:
    """Raise ``exc`` again, for Falcon to close the socket with it."""
    _logger.warning(
        "operation=websocket_http_error status=%s title=%r path=%s",
        exc.status_code,
        exc.title,
        req.path,
    )
    raise exc


async def handle_unexpected_error(
    req: Request,
    resp: Response | None,
    exc: BaseException,
    params: dict[str, typing.Any],
    ws: WebSocket | None = None,
) -> None:
    """Handle uncaught exceptions with a generic JSON payload.

    A WebSocket has no response, so it is closed as an internal error.
    """
    _logger.error("unhandled error category=%s", type(exc).__name__, exc_info=exc)
    if resp is None:
        if ws is not None:
            await ws.close(_WS_INTERNAL_ERROR)
        return
    resp.status = HTTPStatus.INTERNAL_SERVER_ERROR
    resp.media = {
        "title": (
            f"{HTTPStatus.INTERNAL_SERVER_ERROR.value} "
            f"{HTTPStatus.INTERNAL_SERVER_ERROR.phrase}"
        ),
        "description": "An unexpected error occurred.",
    }
