from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.requests import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from supabase import create_client, Client
from supabase.py import Auth
from supabase.exceptions import ClientException
from jose import jwt
from datetime import datetime, timedelta
import os
import logging

# Load environment variables
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
JWT_SECRET = os.getenv("JWT_SECRET")

# Initialize logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Supabase client
supabase_url: str = SUPABASE_URL
supabase_key: str = SUPABASE_KEY
supabase: Client = create_client(supabase_url, supabase_key)

# Initialize FastAPI app
app = FastAPI()

# Initialize CORS
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize JWT authentication
security = HTTPBearer()

# Define a function to verify JWT tokens
def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Define a function to authenticate users
async def authenticate_user(request: Request) -> dict:
    token = await security(request)
    payload = verify_token(token.credentials)
    return payload

# Include routes
from routes.User import user_router
from routes.Todo import todo_router

app.include_router(user_router)
app.include_router(todo_router)

# Define a root endpoint
@app.get("/")
async def root() -> JSONResponse:
    return JSONResponse(content={"message": "Welcome to the todo app"}, status_code=200)

# Define an error handler for 404 errors
@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(content={"error": "Not found"}, status_code=404)

# Define an error handler for 500 errors
@app.exception_handler(500)
async def internal_server_error_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(content={"error": "Internal server error"}, status_code=500)