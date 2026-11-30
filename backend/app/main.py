"""
Awaaz Saathi FastAPI Application Entrypoint.
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router

app = FastAPI(
    title="Awaaz Saathi API",
    description="AI-Powered Multilingual Voice-First Digital Assistant for Rural India",
    version="1.0.0",
)

allowed_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in allowed_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "name": "Awaaz Saathi",
        "tagline": "Tuhadi Awaaz, Tuhada Digital Saathi.",
        "docs": "/docs",
        "health": "/api/health",
    }
