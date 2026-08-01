import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.database import engine, Base
from routers import auth, patient, chat

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Healthcare Bot API", description="FastAPI Backend for AI Healthcare Assistant", version="1.0.0")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(patient.router)
app.include_router(chat.router)

@app.get("/")
def root():
    return {"message": "Welcome to AI Healthcare Bot API"}
