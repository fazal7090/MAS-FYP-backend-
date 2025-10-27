# main.py
from fastapi import FastAPI
from app.routers import users
from app.database import Base, engine
from fastapi.middleware.cors import CORSMiddleware
from app.routers import reports
from app.routers import upload

app = FastAPI(root_path="/api")

#  CORS middleware
origins = [
    "http://localhost:3000",  # Next.js dev server
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,        # or ["*"] for all origins (dev only)
    allow_credentials=True,
    allow_methods=["*"],          # allow POST, GET, OPTIONS, etc.
    allow_headers=["*"],          # allow all headers including Authorization
)

app.include_router(users.router)
app.include_router(reports.router)
app.include_router(upload.router)

@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI backend!"}

@app.get("/health")
def health_check():
    return {"status": "ok"}