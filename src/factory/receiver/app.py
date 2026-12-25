"""The receiver's HTTP routes. It only reports that it is up; webhooks come later."""

from fastapi import FastAPI

# No generated documentation pages: this service will be reachable from the internet
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/healthz")
def health() -> dict[str, str]:
    return {"status": "ok"}
