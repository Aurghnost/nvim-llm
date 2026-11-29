# Architecture and Communication Protocol

## Overview

The Neovim plugin follows a **client-server architecture**, with communication between the two components handled through a JSONL (JSON Lines) protocol.

The architecture is divided into two main components:

- **Server:** An asynchronous Python backend responsible for processing requests.
- **Client:** An asynchronous Lua frontend integrated into Neovim, responsible for sending requests and handling responses.

The client and server communicate by exchanging JSON messages, with each message serialized on a separate line.

## Architecture

```text
┌──────────────────────────────┐
│          Neovim              │
│                              │
│  ┌────────────────────────┐  │
│  │     Lua Client         │  │
│  │                        │  │
│  │  - Send requests       │  │
│  │  - Track request IDs   │  │
│  │  - Handle responses    │  │
│  └────────────┬───────────┘  │
└───────────────┼──────────────┘
                │
                │ JSONL Protocol
                │
┌───────────────▼──────────────┐
│       Python Server          │
│                              │
│  - Asynchronous backend      │
│  - Process incoming requests │
│  - Execute requested methods │
│  - Return responses          │
└──────────────────────────────┘
```

## Communication Protocol

Communication between the client and server uses the JSONL format (JSON Lines).

Each message consists of a valid JSON object followed by a newline character (`\n`).

This allows both components to exchange messages asynchronously over a communication channel.

### Request format

The Lua client sends requests to the Python server using the following structure:

```json
{
  "id": unique_request_id,
  "method": "method_name",
  "params": {}
}
```

Fields:

| Field | Type | Description |
|---|---|---|
| `id` | Number | Unique identifier for the request. |
| `method` | String | Name of the method to execute on the server. |
| `params` | Object | JSON object containing the method parameters. |

Each request must have a unique ID so that its corresponding response can be identified, even when multiple requests are processed concurrently.

### Response format

The Python server sends a response corresponding to each request:

```json
{
  "id": unique_request_id,
  "status": "ok",
  "result": {}
}
```

Fields:

| Field | Type | Description |
|---|---|---|
| `id` | Number | ID of the original request. |
| `status` | String | Execution status: `ok` or `error`. |
| `result` | Object | JSON object containing the result or error details. |

The response must preserve the ID of the original request, allowing the client to match responses to their corresponding requests.

## Methods 

### Ping

**Method name:** "ping"
**Parameters:** empty dict

**Description:** check server connection health 

### Echo

**Method name:** "echo"
**Parameters:** any dict

**Description:** ask the server to send back input parameters as result 

### Doc

**Method name:** "doc"
**Parameters:** dict with `code:str`, `language:str` and `style:str` entries 

**Description:** ask the server for a documented version of `code` in the language `language` with style `style`.
Resulting code is provided in a `text` entry in the response's result JSON

### Refactoring

**Method name:** "refacto"
**Parameters:** dict with `code:str` and `language:str` entries 

**Description:** ask the server for a refactored version of `code` in the language `language`.
Resulting code is provided in a `text` entry in the response's result JSON

## Asynchronous Request Handling

Both the Lua client and Python server operate asynchronously.

For example, the client may send two requests:

```jsonl
{"id":1,"method":"ping","params":{}}
{"id":2,"method":"echo","params":{"value":42}}
```

The server may return the responses in reverse order:

```jsonl
{"id":2,"status":"ok","result":{"value":42}}
{"id":1,"status":"ok","result":{}}
```

The client must therefore rely on request IDs rather than message ordering.

## Error Handling

If a request cannot be processed successfully, the server responds with:

```json
{
  "id": unique_request_id,
  "status": "error",
  "result": {
    "message": "Error message",
	"details": "Optional JSON object communicating more information about the error"
  }
}
```

The response must always include the original request ID, allowing the client to identify which request failed.

