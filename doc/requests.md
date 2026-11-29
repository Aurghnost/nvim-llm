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
  "id": "unique_request_id",
  "method": "method_name",
  "params": {}
}
```

Fields:

| Field | Type | Description |
|---|---|---|
| `id` | String | Unique identifier for the request. |
| `method` | String | Name of the method to execute on the server. |
| `params` | Object | JSON object containing the method parameters. |

Each request must have a unique ID so that its corresponding response can be identified, even when multiple requests are processed concurrently.

#### Methods 

**ping**: no parameters, check server connection health 

**echo**: ask the server to send back input parameters as result 

### Response format

The Python server sends a response corresponding to each request:

```json
{
  "id": "unique_request_id",
  "status": "OK",
  "result": {}
}
```

Fields:

| Field | Type | Description |
|---|---|---|
| `id` | String | ID of the original request. |
| `status` | String | Execution status: `OK` or `error`. |
| `result` | Object | JSON object containing the result or error details. |

The response must preserve the ID of the original request, allowing the client to match responses to their corresponding requests.

## Asynchronous Request Handling

Both the Lua client and Python server operate asynchronously.

This means:

- The client can send multiple requests without waiting for each response before sending the next one.
- The server can process multiple requests asynchronously.
- Responses can arrive in a different order than requests were sent.
- The client uses request IDs to associate each response with its original request.

For example, the client may send two requests:

```jsonl
{"id":"req_1","method":"get_data","params":{}}
{"id":"req_2","method":"update_data","params":{"value":42}}
```

The server may return the responses in reverse order:

```jsonl
{"id":"req_2","status":"OK","result":{}}
{"id":"req_1","status":"OK","result":{"data":"example"}}
```

The client must therefore rely on request IDs rather than message ordering.

## Error Handling

If a request cannot be processed successfully, the server responds with:

```json
{
  "id": "unique_request_id",
  "status": "error",
  "result": {
    "message": "An error occurred while processing the request."
  }
}
```

The response must always include the original request ID, allowing the client to identify which request failed.

