"""Connects to Temporal and waits to be stopped. It has no workflows to run yet."""

import asyncio
import logging
import signal

from temporalio.client import Client

from factory.config import load_settings

log = logging.getLogger("factory.worker")


async def main() -> None:
    settings = load_settings()
    # Fails if Temporal cannot be reached; Kubernetes then starts the worker again
    await Client.connect(settings.temporal_address)
    log.info("Connected to Temporal at %s", settings.temporal_address)

    # Kubernetes asks a pod to stop with SIGTERM, Ctrl-C sends SIGINT
    stop = asyncio.Event()
    for signal_number in (signal.SIGTERM, signal.SIGINT):
        asyncio.get_running_loop().add_signal_handler(signal_number, stop.set)
    await stop.wait()
    log.info("Stopping")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    asyncio.run(main())
