"""
main.py
FastAPI Calculator application.
Provides:
  - A simple HTML frontend (GET /) for interactive use in the browser.
  - JSON API endpoints (POST /add, /subtract, /multiply, /divide) for
    programmatic access and integration testing.
"""
import logging
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from operations import add, subtract, multiply, divide
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)
app = FastAPI(title="FastAPI Calculator")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
class CalculationRequest(BaseModel):
    a: float
    b: float
class CalculationResponse(BaseModel):
    result: float
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    logger.error(f"Handled ValueError: {exc}")
    return JSONResponse(status_code=400, content={"error": str(exc)})
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    logger.info("Serving calculator homepage")
    return templates.TemplateResponse(request, "index.html")
@app.post("/add", response_model=CalculationResponse)
async def api_add(payload: CalculationRequest):
    logger.info(f"API request: add {payload.a} + {payload.b}")
    result = add(payload.a, payload.b)
    return CalculationResponse(result=result)
@app.post("/subtract", response_model=CalculationResponse)
async def api_subtract(payload: CalculationRequest):
    logger.info(f"API request: subtract {payload.a} - {payload.b}")
    result = subtract(payload.a, payload.b)
    return CalculationResponse(result=result)
@app.post("/multiply", response_model=CalculationResponse)
async def api_multiply(payload: CalculationRequest):
    logger.info(f"API request: multiply {payload.a} * {payload.b}")
    result = multiply(payload.a, payload.b)
    return CalculationResponse(result=result)
@app.post("/divide", response_model=CalculationResponse)
async def api_divide(payload: CalculationRequest):
    logger.info(f"API request: divide {payload.a} / {payload.b}")
    try:
        result = divide(payload.a, payload.b)
    except ValueError as e:
        logger.error(f"Division error: {e}")
        raise
    return CalculationResponse(result=result)
