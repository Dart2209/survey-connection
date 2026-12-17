from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select

from app.core.config import settings
from app.core.database import Base, engine, SessionLocal
from app.core.security import hash_password
from app.models import Location, Service, User
from app.routers import auth, admin, catalog, profiles, requests, support


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="RESTful API for connecting clients with professional land surveyors.",
    openapi_url="/api/v1/openapi.json",
    docs_url="/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.allowed_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(Exception)
async def safe_exception_handler(request: Request, exc: Exception):
    if isinstance(exc, JSONResponse):
        return exc
    if settings.environment == "development":
        return JSONResponse(status_code=500, content={"detail": str(exc)})
    return JSONResponse(status_code=500, content={"detail": "An unexpected server error occurred"})


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.scalar(select(User).where(User.role == "SUPER_ADMIN")):
            if settings.super_admin_email and settings.super_admin_password:
                db.add(User(email=settings.super_admin_email.lower(), full_name="Super Administrator", password_hash=hash_password(settings.super_admin_password), role="SUPER_ADMIN", account_status="ACTIVE"))
        if not db.scalar(select(Service).limit(1)):
            db.add_all([
                Service(name="Boundary Survey", description="Establish and verify property boundaries."),
                Service(name="Topographic Survey", description="Map natural and constructed features and elevations."),
                Service(name="Cadastral Survey", description="Survey and document land parcel boundaries."),
            ])
        if not db.scalar(select(Location).limit(1)):
            db.add_all([
                Location(name="Kigali", level="PROVINCE"),
                Location(name="Kigali City", level="PROVINCE"),
                Location(name="Gasabo", level="DISTRICT"),
                Location(name="Kicukiro", level="DISTRICT"),
                Location(name="Nyarugenge", level="DISTRICT"),
            ])
        db.commit()
    finally:
        db.close()


@app.get("/", tags=["System"])
def root():
    return {"name": settings.app_name, "status": "operating", "docs": "/docs", "api": "/api/v1"}


@app.get("/health", tags=["System"])
def health():
    try:
        db = SessionLocal()
        db.execute(select(User).limit(1))
        db.close()
        return {"status": "healthy", "database": "connected"}
    except Exception:
        return JSONResponse(status_code=503, content={"status": "unhealthy", "database": "unavailable"})


app.include_router(auth.router)
app.include_router(catalog.router)
app.include_router(profiles.router)
app.include_router(admin.router)
app.include_router(requests.router)
app.include_router(support.router)
