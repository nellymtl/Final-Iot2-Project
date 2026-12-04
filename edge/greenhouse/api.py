
import threading
import uvicorn

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from actuators import ActuatorController


class PumpRequest(BaseModel):
    duration: int = Field(default=3, ge=1, le=3)


def create_app(actuators, api_key):
    app = FastAPI(title="Smart Greenhouse API")

    @app.post("/pump")
    def manual_pump(
        body: PumpRequest,
        provided_key: str | None = Header(
            default=None,
            alias="X-API-Key",
        ),
    ):
        if not provided_key or provided_key != api_key:
            raise HTTPException(
                status_code=401,
                detail="Unauthorized",
            )

        started = actuators.water_async(body.duration)

        if not started:
            raise HTTPException(
                status_code=409,
                detail="Pump is already running",
            )

        return {
            "message": "Pump activated",
            "duration": body.duration,
        }

    return app


def start_api_thread(actuators, host, port, api_key):
    app = create_app(actuators, api_key)

    def run_server():
        uvicorn.run(
            app,
            host=host,
            port=port,
            log_level="info",
        )

    thread = threading.Thread(
        target=run_server,
        daemon=True,
    )
    thread.start()
