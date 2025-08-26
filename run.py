#!/usr/bin/env python3
"""
Main entry point for running the AutoAI Backend FastAPI application.
"""

import uvicorn

from src.config import settings


def main() -> None:
    """Run the FastAPI application."""
    uvicorn.run(
        "src.api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.log_level.lower(),
        access_log=True,
    )


if __name__ == "__main__":
    main()
