"""Serves the receiver on port 8000."""

import uvicorn

from factory.config import load_settings
from factory.receiver.app import app

if __name__ == "__main__":
    # Not used yet, but a wrong configuration should stop the program at startup
    load_settings()
    uvicorn.run(app, host="0.0.0.0", port=8000)
