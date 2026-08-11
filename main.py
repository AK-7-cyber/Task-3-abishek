from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from database import Base, engine
from routers import auth as auth_router

# Creates auth.db and the "users" table automatically the first time this runs
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DecodeLabs Secure Auth API",
    description="Project 3: Secure Authentication System — Backend Development Training",
    version="1.0.0",
)

app.include_router(auth_router.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Welcome to the DecodeLabs Secure Auth API",
        "docs": "Visit /docs for interactive API documentation",
    }


@app.exception_handler(404)
async def custom_404_handler(request: Request, exc):
    detail = getattr(exc, "detail", None)
    if detail and detail != "Not Found":
        message = detail
    else:
        message = f"The route '{request.url.path}' does not exist on this server."
    return JSONResponse(status_code=404, content={"error": "Not Found", "message": message})
