"""
NFL Complete Analysis API
Main application entry point for comprehensive NFL data analysis
"""

import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import uvicorn

from api.routes import nfl_router
from api.enhanced_routes import enhanced_router
from api.player_routes import player_router
from utils.config import settings
from utils.logger import setup_logger

# Load environment variables
load_dotenv()

# Setup logging
logger = setup_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="NFL Complete Analysis API",
    description="Comprehensive NFL data analysis API with multi-season scraping, player analytics, and matchup dependency analysis",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(nfl_router, prefix="/api/v1")
app.include_router(enhanced_router, prefix="/api/v2")
app.include_router(player_router, prefix="/api/v3")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "NFL Complete Analysis API",
        "version": "3.0.0",
        "docs": "/docs",
        "status": "active",
        "capabilities": [
            "Multi-season NFL data (2020-2024)",
            "Player performance analysis",
            "Matchup dependency analytics",
            "Complete season coverage (all weeks)"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "NFL Complete Analysis API",
        "version": "3.0.0"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_DEBUG
    )