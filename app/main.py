from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health,auth,pages,notes,tags,ai
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(pages.router)
app.include_router(notes.router)
app.include_router(tags.router)
app.include_router(ai.router)