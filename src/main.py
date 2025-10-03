from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager

from .database import create_tables
from .routers import auth_router, movies_router
from .config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await create_tables()
    yield
    # Shutdown
    pass


app = FastAPI(
    title=settings.app_name,
    description="A movie recommendation system using collaborative filtering",
    version="1.0.0",
    lifespan=lifespan
)

# Mount static files
app.mount("/static", StaticFiles(directory="src/static"), name="static")

# Templates
templates = Jinja2Templates(directory="src/templates")

# Include routers
app.include_router(auth_router)
app.include_router(movies_router)


@app.get("/")
async def read_root(request: Request):
    """Home page."""
    return templates.TemplateResponse("home.html", {"request": request})


@app.get("/signup")
async def signup_page(request: Request):
    """Signup page."""
    return templates.TemplateResponse("signup.html", {"request": request})


@app.get("/login")
async def login_page(request: Request):
    """Login page."""
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/movies/{movie_id}")
async def movie_detail_page(request: Request, movie_id: int):
    """Movie detail page."""
    return templates.TemplateResponse("movie_detail.html", {"request": request, "movie_id": movie_id})


@app.get("/debug")
async def debug_page(request: Request):
    """Debug page for troubleshooting."""
    return templates.TemplateResponse("debug.html", {"request": request})
