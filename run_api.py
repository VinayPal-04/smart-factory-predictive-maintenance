"""
Convenience script to start the FastAPI server.

Usage:
    python run_api.py

Or directly with uvicorn:
    uvicorn api.main:app --reload
"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,   # auto-reload on file changes during development
    )
