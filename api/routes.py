"""
API routes for NFL data endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import logging

from scrapers.nfl_scraper import NFLScraper

logger = logging.getLogger(__name__)

nfl_router = APIRouter(tags=["nfl"])

# Initialize scraper
scraper = NFLScraper()

@nfl_router.get("/nfl/week3")
async def get_week_3_data(year: int = Query(2024, description="NFL season year", ge=2000, le=2030)):
    """
    Get comprehensive Week 3 NFL data including games and standings
    
    Args:
        year: NFL season year (default: 2024)
    
    Returns:
        Dictionary containing Week 3 games, AFC standings, NFC standings, and metadata
    """
    try:
        logger.info(f"Fetching Week 3 data for {year}")
        data = scraper.get_week_3_data(year)
        
        if not data or not data.get("games"):
            raise HTTPException(
                status_code=404,
                detail=f"No Week 3 data found for year {year}"
            )
        
        return {
            "status": "success",
            "data": data
        }
        
    except Exception as e:
        logger.error(f"Error fetching Week 3 data: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@nfl_router.get("/nfl/games")
async def get_weekly_games(
    year: int = Query(2024, description="NFL season year", ge=2000, le=2030),
    week: int = Query(3, description="Week number", ge=1, le=22)
):
    """
    Get NFL games for a specific week and year
    
    Args:
        year: NFL season year
        week: Week number (1-18 for regular season, 19-22 for playoffs)
    
    Returns:
        List of games for the specified week
    """
    try:
        logger.info(f"Fetching games for {year} week {week}")
        games = scraper.get_weekly_scores(year, week)
        
        if not games:
            raise HTTPException(
                status_code=404,
                detail=f"No games found for {year} week {week}"
            )
        
        return {
            "status": "success",
            "data": {
                "games": [game.__dict__ for game in games],
                "metadata": {
                    "year": year,
                    "week": week,
                    "total_games": len(games)
                }
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching games: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@nfl_router.get("/nfl/standings")
async def get_team_standings(
    year: int = Query(2024, description="NFL season year", ge=2000, le=2030),
    conference: str = Query("AFC", description="Conference (AFC or NFC)")
):
    """
    Get team standings for a specific conference and year
    
    Args:
        year: NFL season year
        conference: Conference name (AFC or NFC)
    
    Returns:
        List of team standings for the specified conference
    """
    if conference.upper() not in ["AFC", "NFC"]:
        raise HTTPException(
            status_code=400,
            detail="Conference must be either 'AFC' or 'NFC'"
        )
    
    try:
        logger.info(f"Fetching {conference} standings for {year}")
        standings = scraper.get_team_standings(year, conference.upper())
        
        if not standings:
            raise HTTPException(
                status_code=404,
                detail=f"No standings found for {conference} {year}"
            )
        
        return {
            "status": "success",
            "data": {
                "standings": [team.__dict__ for team in standings],
                "metadata": {
                    "year": year,
                    "conference": conference.upper(),
                    "total_teams": len(standings)
                }
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching standings: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@nfl_router.get("/nfl/team/{team_name}")
async def get_team_info(
    team_name: str,
    year: int = Query(2024, description="NFL season year", ge=2000, le=2030)
):
    """
    Get specific team information from both conferences
    
    Args:
        team_name: Team name to search for
        year: NFL season year
    
    Returns:
        Team information if found
    """
    try:
        logger.info(f"Searching for team: {team_name} in {year}")
        
        # Search in both conferences
        afc_standings = scraper.get_team_standings(year, "AFC")
        nfc_standings = scraper.get_team_standings(year, "NFC")
        
        all_teams = afc_standings + nfc_standings
        
        # Find team (case-insensitive partial match)
        team_name_lower = team_name.lower()
        matching_team = None
        
        for team in all_teams:
            if team_name_lower in team.team.lower():
                matching_team = team
                break
        
        if not matching_team:
            raise HTTPException(
                status_code=404,
                detail=f"Team '{team_name}' not found for {year} season"
            )
        
        # Determine conference
        conference = "AFC" if matching_team in afc_standings else "NFC"
        
        return {
            "status": "success",
            "data": {
                "team": matching_team.__dict__,
                "conference": conference,
                "metadata": {
                    "year": year,
                    "search_term": team_name
                }
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching team info: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )