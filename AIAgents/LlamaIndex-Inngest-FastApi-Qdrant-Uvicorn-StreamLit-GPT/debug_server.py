"""
Debug script for running FastAPI server with debugging capabilities
"""

import uvicorn
import os

if __name__ == "__main__":
    # Enable debug mode
    os.environ["DEBUG"] = "1"

    # Run with debugger support
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True, log_level="debug")
