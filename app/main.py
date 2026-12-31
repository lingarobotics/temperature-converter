from __future__ import annotations

import math
import os
from enum import Enum
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

APP_VERSION = os.getenv("APP_VERSION", "0.1.0")
GIT_SHA = os.getenv("GIT_SHA", "local")

class Unit(str, Enum):
    celsius = "celsius"
    fahrenheit = "fahrenheit"
    kelvin = "kelvin"

class ConversionRequest(BaseModel):
    value: float = Field(description="Temperature value to convert")
    from_unit: Unit
    to_unit: Unit

    @field_validator("value")
    @classmethod
    def value_must_be_finite(cls, value: float) -> float:
        if not math.isfinite(value):
            raise ValueError("Temperature must be a finite number")
        return value

def to_celsius(value: float, unit: Unit) -> float:
    if unit == Unit.celsius:
        return value
    if unit == Unit.fahrenheit:
        return (value - 32.0) * 5.0 / 9.0
    return value - 273.15

def from_celsius(value: float, unit: Unit) -> float:
    if unit == Unit.celsius:
        return value
    if unit == Unit.fahrenheit:
        return value * 9.0 / 5.0 + 32.0
    return value + 273.15

def convert_temperature(value: float, from_unit: Unit, to_unit: Unit) -> float:
    if from_unit == Unit.kelvin and value < 0:
        raise ValueError("Kelvin cannot be below absolute zero")
    celsius = to_celsius(value, from_unit)
    result = from_celsius(celsius, to_unit)
    if to_unit == Unit.kelvin and result < 0:
        raise ValueError("Temperature cannot be below absolute zero")
    return round(result, 4)

app = FastAPI(
    title="Temperature Converter",
    description="A small, independently deployable workload for NeuroForge Nexus delivery verification.",
    version=APP_VERSION,
)

static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home() -> str:
    return (static_dir / "index.html").read_text(encoding="utf-8")

@app.get("/health/live")
def liveness() -> dict:
    return {"status": "UP"}

@app.get("/health/ready")
def readiness() -> dict:
    return {"status": "UP", "checks": {"application": "UP"}}

@app.get("/version")
def version() -> dict:
    return {"application": "temperature-converter", "version": APP_VERSION, "revision": GIT_SHA}

@app.post("/api/v1/convert")
def convert(request: ConversionRequest) -> dict:
    try:
        result = convert_temperature(request.value, request.from_unit, request.to_unit)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "input": {"value": request.value, "unit": request.from_unit.value},
        "output": {"value": result, "unit": request.to_unit.value},
    }
