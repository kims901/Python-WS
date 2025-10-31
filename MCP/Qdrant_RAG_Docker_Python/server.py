from mcp.server.fastmcp import FastMCPServer

mcp = FastMCPServer(
    name="RAGMCPServer",
    host="0.0.0.0",
    port=8066,
)


@mcp.tool()
async def hello(name: str) -> str:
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



