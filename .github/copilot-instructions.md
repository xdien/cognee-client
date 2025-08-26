# Copilot Instructions for AI Agents in cognee-client

## Overview
This project implements a Model Context Protocol (MCP) server for Cognee, providing a simple API for knowledge base operations. The codebase is designed for integration with VS Code and other MCP-compatible clients.

## Architecture
- **`cognee_mcp_server.py`**: Main entry point for the MCP server. Handles JSON-RPC requests via stdin/stdout, implements methods like `initialize`, `tools/list`, and `tools/call`.
- **`cognee_client.py`**: Contains an `MCPServer` class for advanced async handling, HTTPX client integration, and structured logging. May be used for more complex deployments or as a library.
- **No external database**: All data is managed in-memory or via simple file operations (unless extended).

## Key Workflows
- **Run the server**: `python cognee_mcp_server.py` (default, simple server)
- **Development**: Edit Python files directly. No build step required.
- **Testing**: No explicit test suite present. Manual testing via MCP client (e.g., VS Code, curl, or custom scripts).
- **Debugging**: Add print/logging statements. Logging is configured in `cognee_client.py`.

## Protocol & Methods
- **MCP Protocol**: Implements `initialize`, `tools/list`, and `tools/call` methods.
- **Tooling**: Example tools include `add_data` (add text to knowledge base) and `search` (query knowledge base).
- **Request/Response**: All communication is via JSON objects on stdin/stdout. See method handlers in `cognee_mcp_server.py` for schemas.

## Conventions & Patterns
- **Entry point**: Use `cognee_mcp_server.py` for the default server. `cognee_client.py` is for advanced/async use cases.
- **Logging**: Use the `logging` module for diagnostics (see `cognee_client.py`).
- **Schema**: Tool schemas are defined inline in the `tools/list` response.
- **Error Handling**: Returns JSON-RPC error objects with `code` and `message` fields.

## Integration Points
- **MCP Client**: Designed for use with VS Code MCP extension or compatible clients.
- **HTTPX**: Used in `cognee_client.py` for outbound HTTP requests if needed.

## Examples
- To add a new tool, update the `tools/list` response and implement a handler in `cognee_mcp_server.py`.
- To extend protocol support, add new method handlers following the existing pattern.

## References
- Key files: `cognee_mcp_server.py`, `cognee_client.py`
- Protocol: [Model Context Protocol](https://github.com/microsoft/vscode-mcp)

---
For questions or unclear conventions, review the method docstrings and inline comments in the main Python files.
