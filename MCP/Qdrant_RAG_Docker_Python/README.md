### Run MCP server

#### Using MCP dev command (recommended for debugging):
```bash
DEBUG=true python MCPServer/server.py
mcp dev MCPServer/server.py
```

#### Using Python directly:
```bash
# From project root
cd MCPServer
python server.py

# Or with debug mode
DEBUG=true python server.py
```

#### With environment variables:
```bash
# Debug mode with stdio transport (default)
DEBUG=true TRANSPORT=stdio mcp dev MCPServer/server.py

# Debug mode with SSE transport
DEBUG=true TRANSPORT=sse python MCPServer/server.py
```

docker pull qdrant/qdrant

docker run -d --name qdrantRagDb -p 6333:6333 -v "$(pwd)/qdrant_storage:/qdrant/storage" qdrant/qdrant

check Qdrant dashboard: http://localhost:6333/dashboard#/welcome