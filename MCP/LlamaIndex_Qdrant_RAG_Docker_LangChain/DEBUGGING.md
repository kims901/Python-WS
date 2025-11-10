# Debugging MCP Server Lifespan

This guide explains how to debug the MCP server lifespan and common issues.

## What is Server Lifespan?

The server lifespan manages the startup and shutdown lifecycle of the MCP server:
- **Startup**: Runs when the server starts (before it accepts connections)
- **Runtime**: Server is running and handling requests
- **Shutdown**: Runs when the server is shutting down (cleanup)

## Fixed Issues

### 1. **Critical Bug: Yield in Finally Block** ❌→✅
**Problem**: The original code had a `yield` statement in the `finally` block, which is incorrect and causes runtime errors.

**Fixed**: Removed the yield from finally block. The finally block now only contains cleanup code.

### 2. **Missing Error Handling** ❌→✅
**Problem**: No error handling for PDF loading, making it hard to debug failures.

**Fixed**: Added try-catch blocks with detailed logging.

### 3. **No Debugging Visibility** ❌→✅
**Problem**: No logging to understand what's happening during startup/shutdown.

**Fixed**: Added comprehensive logging with emojis for easy identification.

## How to Debug

### 1. Enable Debug Logging

#### Using `mcp dev` command (recommended):
```bash
# From project root
DEBUG=true mcp dev MCPServer/server.py
```

#### Using Python directly:
```bash
# From project root
DEBUG=true python MCPServer/server.py

# Or from MCPServer directory
cd MCPServer
DEBUG=true python server.py
```

#### With stdio transport:
```bash
DEBUG=true TRANSPORT=stdio mcp dev MCPServer/server.py
```

### 2. Check Logs

The server now logs important events:

- 🚀 **Startup phase**: Server is starting
- 📄 **PDF loading**: Loading PDF document
- ✅ **Success**: Operation completed successfully
- ❌ **Error**: Something went wrong (check full traceback)
- 🛑 **Shutdown phase**: Server is shutting down
- 🧹 **Cleanup**: Cleaning up resources

### 3. Common Issues and Solutions

#### Issue: PDF Not Loading
**Symptoms**: Logs show "Failed to load PDF" error

**Solutions**:
- Check that `PDF/Graph.pdf` exists relative to the server directory
- Verify file permissions
- Check if dependencies (llama-index, openai) are installed
- Verify OpenAI API key is set in `.env` file

#### Issue: Server Doesn't Start
**Symptoms**: Server crashes immediately

**Solutions**:
- Check logs for specific error messages
- Verify all dependencies are installed: `uv sync`
- Check if port 8098 is already in use (for SSE transport)
- Verify MCP server configuration

#### Issue: Lifespan Context Not Available
**Symptoms**: `ctx.request.lifespan_context` is None or has wrong values

**Solutions**:
- Ensure lifespan function yields the context properly
- Check that lifespan is passed to FastMCP constructor
- Verify the context is being accessed correctly in tools

### 4. Testing Lifespan

#### Test Startup
```python
# The lifespan function runs automatically when server starts
# Check logs for:
# - "Starting MCP server lifespan - startup phase"
# - "PDF loaded successfully"
# - "MCP server startup complete"
```

#### Test Shutdown
```python
# Send SIGTERM or SIGINT to the server
# Check logs for:
# - "Starting MCP server lifespan - shutdown phase"
# - "Cleaning up resources"
# - "MCP server shutdown complete"
```

### 5. Manual Testing

#### Test with `mcp dev` (Recommended)
```bash
# From project root - uses stdio transport by default
mcp dev MCPServer/server.py

# With debug mode
DEBUG=true mcp dev MCPServer/server.py
```

#### Test with Python directly (SSE Transport)
```bash
# From project root
python MCPServer/server.py
# Server should start and log startup messages
# Press Ctrl+C to test shutdown
```

#### Test with stdio Transport
```bash
# From project root
TRANSPORT=stdio python MCPServer/server.py

# Or using mcp dev (stdio is default)
mcp dev MCPServer/server.py
```

#### Test with Debug Mode
```bash
# From project root
DEBUG=true python MCPServer/server.py

# Or with mcp dev
DEBUG=true mcp dev MCPServer/server.py
```

### 6. Debugging Tools

#### Check Context State
Add this tool to inspect the lifespan context:

```python
@mcp.tool(name="check_context", description="Check the current lifespan context state.")
async def check_context(ctx: Context[ServerSession, AppContext]) -> str:
    context = ctx.request.lifespan_context
    return f"PDF Ingested: {context.isPDFIngested}, Chunks: {len(context.pdf_chunks)}"
```

#### Add Breakpoints
For deeper debugging, add breakpoints in the lifespan function:

```python
import pdb; pdb.set_trace()  # Python debugger
# or use your IDE's debugger
```

### 7. Lifecycle Flow

```
1. Server starts
   ↓
2. app_lifespan() called
   ↓
3. Startup phase (before yield)
   - Load PDF
   - Process documents
   - Initialize resources
   ↓
4. Yield context (server ready)
   ↓
5. Server running (handling requests)
   ↓
6. Shutdown signal received
   ↓
7. Finally block (cleanup)
   - Close connections
   - Release resources
   - Log shutdown
   ↓
8. Server stopped
```

## Best Practices

1. **Always log important events** in lifespan
2. **Handle errors gracefully** - don't let lifespan failures crash silently
3. **Clean up resources** in the finally block
4. **Don't yield in finally** - that's a bug!
5. **Use context for state** - store initialization results in context
6. **Test shutdown** - ensure cleanup works correctly

## Environment Variables

- `DEBUG=true`: Enable debug logging
- `TRANSPORT=sse|stdio`: Choose transport mode
- `OPENAI_API_KEY`: Required for embeddings (in `.env`)

## Related Files

- `MCPServer/server.py`: Main server file with lifespan
- `MCPServer/data_loader.py`: PDF loading logic
- `MCPServer/vector_db.py`: Vector database operations
- `.env`: Environment variables (API keys, etc.)

