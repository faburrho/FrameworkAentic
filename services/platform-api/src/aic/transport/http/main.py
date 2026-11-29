from fastapi import FastAPI

app = FastAPI(title="FrameworkAgentic Platform API")


@app.get("/health/live")
def liveness() -> dict[str, str]:
    return {"status": "alive"}


@app.get("/health/ready")
def readiness() -> dict[str, str]:
    return {"status": "ready"}
