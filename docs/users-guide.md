# User's guide

This guide is for people who call the chat service.

## Chat over a WebSocket

`/ws/chat` accepts WebSocket connections; before this release it answered 404.
Sign in first: send `POST /login` with HTTP Basic credentials, and pass the
`session` cookie it returns with the WebSocket request.

Each message is a JSON object with a `transaction_id`, a `message` and,
optionally, a `model`. Replies carry the same `transaction_id`, so several
requests can share one connection. The
[AsyncAPI description](websocket-chat-api-asyncapi.yaml) gives the fields.

The server closes the socket when it cannot go on:

| Close code | Meaning                                                      |
| ---------- | ------------------------------------------------------------ |
| 3000 + N   | The request failed as HTTP status N; 3404 is an unknown path |
| 1011       | An unexpected error, such as a message that is not JSON      |

_Table 1: WebSocket close codes._
