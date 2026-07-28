"""
main.py
FastAPI Calculator application.
Provides:
  - A simple HTML frontend (GET /) for interactive use in the browser.
  - JSON API endpoints (POST /add, /subtract, /multiply, /divide) for
    programmatic access and integration testing.
  - JWT-based user registration and login (POST /register, POST /login).
"""
import logging
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, EmailStr, field_validator
from sqlalchemy.orm import Session

from auth import create_access_token, hash_password, verify_password
from database import Base, engine, get_db
from models import User
from operations import add, subtract, multiply, divide

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create the users table if it doesn't already exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI Calculator")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


class CalculationRequest(BaseModel):
    a: float
    b: float


class CalculationResponse(BaseModel):
    result: float


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    logger.error(f"Handled ValueError: {exc}")
    return JSONResponse(status_code=400, content={"error": str(exc)})


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    logger.info("Serving calculator homepage")
    return templates.TemplateResponse(request, "index.html")


@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html")


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html")


@app.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    logger.info(f"Registration attempt for {payload.email}")
    existing_user = db.query(User).filter(User.email == payload.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(email=payload.email, hashed_password=hash_password(payload.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token({"sub": new_user.email})
    logger.info(f"User registered: {new_user.email}")
    return AuthResponse(access_token=token)


@app.post("/login", response_model=AuthResponse)
async def login(payload: LoginRequest, db: Session = Depends(get_db)):
    logger.info(f"Login attempt for {payload.email}")
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        logger.warning(f"Failed login for {payload.email}")
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": user.email})
    logger.info(f"User logged in: {user.email}")
    return AuthResponse(access_token=token)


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
