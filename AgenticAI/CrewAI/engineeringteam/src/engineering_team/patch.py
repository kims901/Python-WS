"""Monkey-patches for CrewAI 1.14.4 bugs. Re-verify both on a crewai upgrade.

1. HTTPS MCP tool names are sanitized on discovery but the sanitized name is then
   sent back to the server, so any server tool whose name contains hyphens
   (e.g. Context7's `resolve-library-id`) becomes unreachable.
2. Gemini rejects requests that end with a model turn, which CrewAI sends when an
   agent reaches max_iter (see the bottom of this file).

Importing this module applies the patches as a side effect.
"""
import asyncio
from typing import Any, cast

from crewai.mcp.tool_resolver import MCPToolResolver
from crewai.tools.base_tool import BaseTool
from crewai.tools.mcp_tool_wrapper import MCPToolWrapper
from crewai.utilities.string_utils import sanitize_tool_name


def _resolve_external(self, mcp_ref: str) -> list[BaseTool]:
    from mcp import ClientSession
    from mcp.client.streamable_http import streamablehttp_client

    if "#" in mcp_ref:
        server_url, specific_tool = mcp_ref.split("#", 1)
    else:
        server_url, specific_tool = mcp_ref, None

    server_params = {"url": server_url}
    server_name = self._extract_server_name(server_url)
    sanitized_specific = sanitize_tool_name(specific_tool) if specific_tool else None

    async def _list_mcp_tools() -> list[Any]:
        async with streamablehttp_client(server_url) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                return list((await session.list_tools()).tools)

    try:
        mcp_tools = asyncio.run(_list_mcp_tools())
    except Exception as e:
        self._logger.log("warning", f"Failed to connect to MCP server {server_url}: {e}")
        return []

    tools: list[BaseTool] = []
    for mcp_tool in mcp_tools:
        sanitized = sanitize_tool_name(mcp_tool.name)
        if sanitized_specific and sanitized != sanitized_specific:
            continue
        args_schema = None
        if getattr(mcp_tool, "inputSchema", None):
            args_schema = self._json_schema_to_pydantic(sanitized, mcp_tool.inputSchema)
        schema = {
            "description": getattr(mcp_tool, "description", ""),
            "args_schema": args_schema,
        }
        try:
            wrapper = MCPToolWrapper(
                mcp_server_params=server_params,
                tool_name=sanitized,
                tool_schema=schema,
                server_name=server_name,
            )
            # Preserve the unsanitized server-side name so call_tool reaches the real tool.
            wrapper._original_tool_name = mcp_tool.name
            tools.append(wrapper)
        except Exception as e:
            self._logger.log("warning", f"Failed to create MCP tool wrapper for {sanitized}: {e}")

    return cast(list[BaseTool], tools)


MCPToolResolver._resolve_external = _resolve_external


# ---------------------------------------------------------------------------
# Gemini: "Requests ending with a model turn are not supported" (400).
# When an agent reaches max_iter, CrewAI appends its "give your final answer now"
# instruction as an *assistant* message and calls the LLM once more. Gemini rejects
# any request whose last turn is the model's, so the task fails instead of
# finishing. Send that trailing instruction as a user turn instead.
# ---------------------------------------------------------------------------
from google.genai import types  # noqa: E402

from crewai.llms.providers.gemini.completion import GeminiCompletion  # noqa: E402

_format_messages_for_gemini = GeminiCompletion._format_messages_for_gemini


def _format_messages_ending_with_user(self, messages):
    contents, system_instruction = _format_messages_for_gemini(self, messages)
    if contents and contents[-1].role == "model":
        last = contents[-1]
        if any(part.function_call for part in last.parts or []):
            contents.append(types.Content(role="user", parts=[types.Part.from_text(text="Continue.")]))
        else:
            last.role = "user"
    return contents, system_instruction


GeminiCompletion._format_messages_for_gemini = _format_messages_ending_with_user
