import logging
import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("telemetry")

TARGET_FIRMWARE_VERSION = os.getenv("TARGET_FIRMWARE_VERSION", "").strip()
APP_VERSION = os.getenv("APP_VERSION", "local")


@asynccontextmanager
async def lifespan(_: FastAPI):
    log.info(
        "start STU_ID=%s STU_VARIANT=%s APP_VERSION=%s TARGET_FIRMWARE_VERSION=%s",
        os.getenv("STU_ID", "230257"),
        os.getenv("STU_VARIANT", "11"),
        APP_VERSION,
        TARGET_FIRMWARE_VERSION,
    )
    try:
        yield
    finally:
        log.info("graceful shutdown complete")


app = FastAPI(title="СмартДом · telemetry", lifespan=lifespan)


@app.get("/health/live")
async def live():
    return {"status": "alive"}


@app.get("/health/ready")
async def ready():
    if not TARGET_FIRMWARE_VERSION:
        raise HTTPException(status_code=503, detail="configuration unavailable")
    return {"status": "ready"}


@app.get("/")
async def release():
    return {"service": "telemetry", "app_version": APP_VERSION, "release": "v2"}


@app.get("/devices/{device_id}/status")
async def get_status(device_id: str, current_firmware_version: str):
    await ready()
    return {
        "device_id": device_id,
        "current_firmware_version": current_firmware_version,
        "target_firmware_version": TARGET_FIRMWARE_VERSION,
        "update_required": current_firmware_version != TARGET_FIRMWARE_VERSION,
        "app_version": APP_VERSION,
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8091")), timeout_graceful_shutdown=10)
