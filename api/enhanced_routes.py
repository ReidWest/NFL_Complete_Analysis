"""
Enhanced API routes for comprehensive NFL data scraping (2020-2024)
"""

from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from typing import List, Optional
import logging
from datetime import datetime

from scrapers.enhanced_nfl_scraper import EnhancedNFLScraper

logger = logging.getLogger(__name__)

enhanced_router = APIRouter(tags=["enhanced-nfl"])

# Initialize enhanced scraper
enhanced_scraper = EnhancedNFLScraper()

@enhanced_router.get("/nfl/comprehensive/all-seasons")
async def scrape_all_seasons(
    background_tasks: BackgroundTasks,
    seasons: str = Query("2020,2021,2022,2023,2024", description="Comma-separated list of seasons")
):
    """
    Scrape comprehensive NFL data for multiple seasons (2020-2024)
    This is a long-running operation that will run in the background
    """
    try:
        season_list = [int(year.strip()) for year in seasons.split(",")]
        
        # Validate seasons
        for year in season_list:
            if year < 2000 or year > 2030:
                raise HTTPException(status_code=400, detail=f"Invalid season: {year}")
        
        # Start background task
        background_tasks.add_task(
            _scrape_comprehensive_data, 
            season_list
        )
        
        return {
            "status": "started",
            "message": f"Comprehensive scraping started for seasons: {season_list}",
            "estimated_duration_minutes": len(season_list) * 15,  # Rough estimate
            "data_types": [
                "season_standings",
                "weekly_games", 
                "team_schedules",
                "playoff_games"
            ]
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid season format. Use comma-separated years.")
    except Exception as e:
        logger.error(f"Error starting comprehensive scrape: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to start scraping: {str(e)}")

@enhanced_router.get("/nfl/specific-data")
async def scrape_specific_data(
    data_types: str = Query("standings,games", description="Comma-separated data types: standings, games, playoffs, team_schedules"),
    seasons: str = Query("2020,2021,2022,2023,2024", description="Comma-separated list of seasons")
):
    """
    Scrape specific types of NFL data for given seasons
    """
    try:
        data_type_list = [dt.strip() for dt in data_types.split(",")]
        season_list = [int(year.strip()) for year in seasons.split(",")]
        
        # Validate data types
        valid_types = ['standings', 'games', 'playoffs', 'team_schedules']
        for dt in data_type_list:
            if dt not in valid_types:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Invalid data type '{dt}'. Valid types: {valid_types}"
                )
        
        logger.info(f"Scraping data types {data_type_list} for seasons {season_list}")
        data = enhanced_scraper.scrape_specific_data_types(data_type_list, season_list)
        
        return {
            "status": "success",
            "data": data,
            "summary": {
                "data_types_scraped": data_type_list,
                "seasons_scraped": season_list,
                "total_records": sum(len(v) for v in data.values() if isinstance(v, list))
            }
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid format. Use comma-separated values.")
    except Exception as e:
        logger.error(f"Error scraping specific data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")

@enhanced_router.get("/nfl/seasons/{year}/complete")
async def get_complete_season_data(year: int):
    """
    Get all available data for a specific season
    """
    if year < 2000 or year > 2030:
        raise HTTPException(status_code=400, detail="Year must be between 2000 and 2030")
    
    try:
        logger.info(f"Scraping complete data for {year} season")
        
        # Get standings
        afc_standings, nfc_standings = enhanced_scraper.scrape_season_standings(year)
        
        # Get all regular season games
        all_games = []
        for week in range(1, 19):
            games = enhanced_scraper.scrape_weekly_games(year, week)
            all_games.extend(games)
        
        # Get playoff games
        playoff_games = []
        for week in range(19, 23):
            games = enhanced_scraper.scrape_weekly_games(year, week)
            playoff_games.extend(games)
        
        return {
            "status": "success",
            "season": year,
            "data": {
                "standings": {
                    "afc": [team.__dict__ for team in afc_standings],
                    "nfc": [team.__dict__ for team in nfc_standings]
                },
                "regular_season_games": [game.__dict__ for game in all_games],
                "playoff_games": [game.__dict__ for game in playoff_games]
            },
            "summary": {
                "total_teams": len(afc_standings) + len(nfc_standings),
                "total_regular_season_games": len(all_games),
                "total_playoff_games": len(playoff_games),
                "scraped_at": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Error scraping complete season data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to scrape season data: {str(e)}")

@enhanced_router.get("/nfl/team/{team_code}/multi-season")
async def get_team_multi_season_data(
    team_code: str,
    seasons: str = Query("2020,2021,2022,2023,2024", description="Comma-separated list of seasons")
):
    """
    Get comprehensive data for a specific team across multiple seasons
    """
    try:
        team_upper = team_code.upper()
        if team_upper not in enhanced_scraper.TEAMS:
            raise HTTPException(
                status_code=404, 
                detail=f"Team '{team_code}' not found. Valid teams: {enhanced_scraper.TEAMS}"
            )
        
        season_list = [int(year.strip()) for year in seasons.split(",")]
        
        team_data = []
        for year in season_list:
            logger.info(f"Scraping {team_upper} data for {year}")
            schedule = enhanced_scraper.scrape_team_schedule(team_upper, year)
            team_data.extend(schedule)
        
        return {
            "status": "success",
            "team": team_upper,
            "seasons": season_list,
            "data": {
                "games": [game.__dict__ for game in team_data]
            },
            "summary": {
                "total_games": len(team_data),
                "seasons_covered": len(season_list),
                "games_per_season": len(team_data) / len(season_list) if season_list else 0
            }
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid season format")
    except Exception as e:
        logger.error(f"Error scraping team data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to scrape team data: {str(e)}")

@enhanced_router.get("/nfl/data-options")
async def get_data_options():
    """
    Get all available data scraping options and their descriptions
    """
    return {
        "available_data_types": {
            "standings": {
                "description": "Team standings with win/loss records and stats",
                "url_pattern": "https://www.pro-football-reference.com/years/{year}/",
                "includes": ["wins", "losses", "ties", "points_for", "points_against", "strength_of_schedule"]
            },
            "games": {
                "description": "Game-by-game results and scores",
                "url_pattern": "https://www.pro-football-reference.com/years/{year}/week_{week}.htm",
                "includes": ["date", "teams", "scores", "overtime", "week", "season"]
            },
            "playoffs": {
                "description": "Playoff games (weeks 19-22)",
                "url_pattern": "https://www.pro-football-reference.com/years/{year}/week_{week}.htm",
                "includes": ["playoff_round", "date", "teams", "scores"]
            },
            "team_schedules": {
                "description": "Individual team schedules and game stats",
                "url_pattern": "https://www.pro-football-reference.com/teams/{team}/{year}.htm",
                "includes": ["opponent", "home_away", "result", "points", "yards", "turnovers"]
            }
        },
        "available_seasons": list(range(2000, 2025)),
        "recommended_seasons": [2020, 2021, 2022, 2023, 2024],
        "nfl_teams": enhanced_scraper.TEAMS,
        "scraping_info": {
            "rate_limit": "1 second between requests",
            "retry_logic": "3 attempts with exponential backoff",
            "data_format": "JSON",
            "storage_location": "./scraped_data/"
        }
    }

@enhanced_router.get("/nfl/sample-urls")
async def get_sample_urls():
    """
    Get sample URLs that the scraper targets for different data types
    """
    return {
        "sample_urls": {
            "2024_season_standings": "https://www.pro-football-reference.com/years/2024/",
            "2024_week_3_games": "https://www.pro-football-reference.com/years/2024/week_3.htm",
            "2023_week_1_games": "https://www.pro-football-reference.com/years/2023/week_1.htm",
            "patriots_2024_schedule": "https://www.pro-football-reference.com/teams/nwe/2024.htm",
            "cowboys_2023_schedule": "https://www.pro-football-reference.com/teams/dal/2023.htm",
            "2024_wildcard_playoff": "https://www.pro-football-reference.com/years/2024/week_19.htm",
            "2023_super_bowl": "https://www.pro-football-reference.com/years/2023/week_22.htm"
        },
        "url_patterns": {
            "season_standings": "https://www.pro-football-reference.com/years/{year}/",
            "weekly_games": "https://www.pro-football-reference.com/years/{year}/week_{week}.htm",
            "team_schedule": "https://www.pro-football-reference.com/teams/{team_code}/{year}.htm"
        },
        "html_elements_scraped": {
            "standings": "table#afc_standings, table#nfc_standings",
            "games": "table#games",
            "team_games": "table#games (team-specific page)"
        }
    }

async def _scrape_comprehensive_data(seasons: List[int]):
    """Background task to scrape comprehensive data"""
    try:
        logger.info(f"Starting comprehensive background scrape for seasons: {seasons}")
        result = enhanced_scraper.scrape_all_seasons_data(seasons)
        logger.info(f"Comprehensive scrape completed: {result['metadata']}")
    except Exception as e:
        logger.error(f"Comprehensive scrape failed: {str(e)}")