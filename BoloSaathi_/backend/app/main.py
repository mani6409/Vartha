from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    from .database.connection import Base, engine, SessionLocal
    from .database import models
    from .database.seed import seed_national_schemes

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(models.Scheme).first() is None:
            seed_national_schemes(db)
    finally:
        db.close()
    yield

app = FastAPI(title="BoloSaathi API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

from .api import health, schemes, chat
app.include_router(health.router, prefix="/api")
app.include_router(schemes.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
