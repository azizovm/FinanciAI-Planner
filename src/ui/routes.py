from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

router = APIRouter(tags=["UI"])


@router.get("/", response_class=HTMLResponse)
def index(request: Request):
    with open(TEMPLATES_DIR / "welcome.html", "r") as f:
        return f.read()


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    with open(TEMPLATES_DIR / "login.html", "r") as f:
        return f.read()


@router.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request):
    with open(TEMPLATES_DIR / "signup.html", "r") as f:
        return f.read()


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    with open(TEMPLATES_DIR / "index.html", "r") as f:
        return f.read()
