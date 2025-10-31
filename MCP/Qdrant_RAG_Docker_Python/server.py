from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    name="RAGMCPServer",
)


@mcp.tool(name="hello", description="Greets the user by name.")
async def hello(name: str) -> str:
    """
    A simple tool that greets the user by name.
    """
    return f"Hello, {name}!"


if __name__ == "__main__":
    transport = "stdio"
    if transport == "stdio":
        print("Starting RAGMCPServer with stdio transport")
        mcp.run(transport=transport)
    elif transport == "sse":
        print("Starting RAGMCPServer with sse transport")
        mcp.run(transport=transport)
    else:
        raise ValueError(f"Unsupported transport: {transport}")
