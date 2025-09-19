"""
Player Data API Routes for Advanced NFL Analysis
"""

from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from typing import List, Optional
import logging
from datetime import datetime

from scrapers.player_advanced_scraper import PlayerAdvancedScraper

logger = logging.getLogger(__name__)

player_router = APIRouter(tags=["player-analysis"])

# Initialize player scraper
player_scraper = PlayerAdvancedScraper()

@player_router.get("/players/{player_name}/game-logs")
async def get_player_game_logs(
    player_name: str,
    seasons: str = Query("2023,2024", description="Comma-separated seasons")
):
    """
    Get comprehensive game logs for a specific player
    """
    try:
        season_list = [int(year.strip()) for year in seasons.split(",")]
        
        logger.info(f"Fetching game logs for {player_name} - seasons: {season_list}")
        game_logs = player_scraper.scrape_player_game_logs(player_name, season_list)
        
        if not game_logs:
            raise HTTPException(
                status_code=404,
                detail=f"No game logs found for {player_name} in seasons {season_list}"
            )
        
        return {
            "status": "success",
            "player": player_name,
            "seasons": season_list,
            "data": {
                "game_logs": [log.__dict__ for log in game_logs],
                "total_games": len(game_logs),
                "seasons_covered": len(season_list)
            }
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid season format")
    except Exception as e:
        logger.error(f"Error fetching player game logs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch game logs: {str(e)}")

@player_router.get("/analysis/qb-vs-defense")
async def analyze_qb_vs_defense(
    quarterbacks: str = Query(..., description="Comma-separated QB names"),
    seasons: str = Query("2022,2023,2024", description="Comma-separated seasons")
):
    """
    Analyze quarterback performance vs good and bad pass defenses
    
    This endpoint answers: "Do certain QBs perform disproportionately better vs bad pass defenses?"
    """
    try:
        qb_list = [qb.strip() for qb in quarterbacks.split(",")]
        season_list = [int(year.strip()) for year in seasons.split(",")]
        
        logger.info(f"Analyzing QB vs defense: {qb_list} for seasons {season_list}")
        analysis = player_scraper.analyze_qb_vs_defense(qb_list, season_list)
        
        if not analysis:
            raise HTTPException(
                status_code=404,
                detail=f"No analysis data found for QBs: {qb_list}"
            )
        
        # Calculate insights
        insights = []
        for qb, data in analysis.items():
            if data.get('vs_top_10_defense') and data.get('vs_bottom_10_defense'):
                top_10_avg = data['vs_top_10_defense'].get('passing_yards', 0)
                bottom_10_avg = data['vs_bottom_10_defense'].get('passing_yards', 0)
                differential = bottom_10_avg - top_10_avg
                
                insights.append({
                    'player': qb,
                    'yards_differential': differential,
                    'top_10_avg': top_10_avg,
                    'bottom_10_avg': bottom_10_avg,
                    'exploitation_factor': round(differential / top_10_avg * 100, 1) if top_10_avg > 0 else 0
                })
        
        return {
            "status": "success",
            "analysis_type": "QB vs Pass Defense Quality",
            "quarterbacks": qb_list,
            "seasons": season_list,
            "data": analysis,
            "insights": {
                "differential_ranking": sorted(insights, key=lambda x: x['yards_differential'], reverse=True),
                "methodology": "Compares performance vs top 10 defenses vs bottom 10 defenses",
                "interpretation": "Higher differentials indicate greater matchup dependency"
            }
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid input format")
    except Exception as e:
        logger.error(f"Error in QB vs defense analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@player_router.get("/analysis/rb-vs-defense") 
async def analyze_rb_vs_defense(
    running_backs: str = Query(..., description="Comma-separated RB names"),
    seasons: str = Query("2022,2023,2024", description="Comma-separated seasons")
):
    """
    Analyze running back performance vs good and bad run defenses
    
    This endpoint answers: "Which RBs have the biggest performance gap vs good/bad run defenses?"
    """
    try:
        rb_list = [rb.strip() for rb in running_backs.split(",")]
        season_list = [int(year.strip()) for year in seasons.split(",")]
        
        logger.info(f"Analyzing RB vs run defense: {rb_list} for seasons {season_list}")
        analysis = player_scraper.analyze_rb_vs_defense(rb_list, season_list)
        
        if not analysis:
            raise HTTPException(
                status_code=404,
                detail=f"No analysis data found for RBs: {rb_list}"
            )
        
        # Calculate insights
        insights = []
        for rb, data in analysis.items():
            differential = data.get('performance_differential', {})
            if differential:
                insights.append({
                    'player': rb,
                    'yards_differential': differential.get('yards_differential', 0),
                    'ypc_differential': differential.get('ypc_differential', 0),
                    'td_differential': differential.get('td_differential', 0),
                    'vs_good_defense': data.get('vs_good_run_defense', {}),
                    'vs_bad_defense': data.get('vs_bad_run_defense', {})
                })
        
        return {
            "status": "success",
            "analysis_type": "RB vs Run Defense Quality",
            "running_backs": rb_list,
            "seasons": season_list,
            "data": analysis,
            "insights": {
                "yards_differential_ranking": sorted(insights, key=lambda x: x['yards_differential'], reverse=True),
                "ypc_differential_ranking": sorted(insights, key=lambda x: x['ypc_differential'], reverse=True),
                "methodology": "Compares performance vs good run defenses (≤100 yds/game) vs bad run defenses (≥140 yds/game)",
                "interpretation": "Higher differentials indicate greater matchup dependency"
            }
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid input format")
    except Exception as e:
        logger.error(f"Error in RB vs defense analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@player_router.get("/analysis/weather-impact")
async def analyze_weather_impact(
    players: str = Query(..., description="Comma-separated player names"),
    seasons: str = Query("2022,2023,2024", description="Comma-separated seasons"),
    weather_conditions: str = Query("rain,snow,wind,cold", description="Weather conditions to analyze")
):
    """
    Analyze player performance in different weather conditions
    
    This endpoint answers: "Do specific players perform better/worse in certain weather?"
    """
    try:
        player_list = [player.strip() for player in players.split(",")]
        season_list = [int(year.strip()) for year in seasons.split(",")]
        weather_list = [condition.strip() for condition in weather_conditions.split(",")]
        
        # Note: This is a placeholder - full weather analysis would require additional scraping
        return {
            "status": "success",
            "analysis_type": "Weather Impact Analysis",
            "players": player_list,
            "seasons": season_list,
            "weather_conditions": weather_list,
            "message": "Weather analysis requires additional development to scrape weather data from individual games",
            "implementation_status": "planned"
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid input format")
    except Exception as e:
        logger.error(f"Error in weather analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@player_router.get("/analysis/comprehensive")
async def comprehensive_player_analysis(
    background_tasks: BackgroundTasks,
    positions: str = Query("QB,RB,WR", description="Comma-separated positions"),
    seasons: str = Query("2022,2023,2024", description="Comma-separated seasons"),
    analysis_types: str = Query("vs_defense_quality,weather_impact", description="Analysis types")
):
    """
    Run comprehensive player analysis for multiple positions and analysis types
    
    This is a background task that will analyze performance patterns across positions
    """
    try:
        position_list = [pos.strip().upper() for pos in positions.split(",")]
        season_list = [int(year.strip()) for year in seasons.split(",")]
        analysis_list = [analysis.strip() for analysis in analysis_types.split(",")]
        
        # Validate positions
        valid_positions = ['QB', 'RB', 'WR', 'TE']
        for pos in position_list:
            if pos not in valid_positions:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid position '{pos}'. Valid positions: {valid_positions}"
                )
        
        # Start background analysis
        background_tasks.add_task(
            _run_comprehensive_analysis,
            position_list,
            season_list, 
            analysis_list
        )
        
        return {
            "status": "started",
            "message": f"Comprehensive analysis started for {position_list}",
            "positions": position_list,
            "seasons": season_list,
            "analysis_types": analysis_list,
            "estimated_duration_minutes": len(position_list) * len(season_list) * 5,
            "results_location": "./player_data/ and ./analysis_results/"
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid input format")
    except Exception as e:
        logger.error(f"Error starting comprehensive analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to start analysis: {str(e)}")

@player_router.get("/players/top-performers")
async def get_top_performers(
    position: str = Query(..., description="Position (QB, RB, WR, TE)"),
    seasons: str = Query("2023,2024", description="Comma-separated seasons"),
    metric: str = Query("yards", description="Metric to rank by (yards, tds, etc)"),
    limit: int = Query(10, description="Number of players to return")
):
    """
    Get top performing players by position and metric
    """
    try:
        position = position.upper()
        season_list = [int(year.strip()) for year in seasons.split(",")]
        
        if position not in ['QB', 'RB', 'WR', 'TE']:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid position '{position}'. Valid: QB, RB, WR, TE"
            )
        
        # Get top players for this position (placeholder implementation)
        top_players = player_scraper._get_top_players_by_position([position], season_list)
        players = top_players.get(position, [])[:limit]
        
        return {
            "status": "success",
            "position": position,
            "metric": metric,
            "seasons": season_list,
            "top_performers": players,
            "note": "This returns sample top players. Full implementation would rank by specific metrics."
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid input format")
    except Exception as e:
        logger.error(f"Error fetching top performers: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch top performers: {str(e)}")

@player_router.get("/analysis/methodology")
async def get_analysis_methodology():
    """
    Get detailed information about analysis methodologies and data sources
    """
    return {
        "analysis_methods": {
            "qb_vs_defense": {
                "description": "Compares QB performance vs top 10 and bottom 10 pass defenses",
                "metrics": ["passing_yards", "passing_tds", "interceptions", "passer_rating"],
                "defense_classification": {
                    "top_10": "Teams ranked 1-10 in pass defense",
                    "bottom_10": "Teams ranked 23-32 in pass defense"
                },
                "interpretation": "Higher differentials indicate greater matchup dependency"
            },
            "rb_vs_defense": {
                "description": "Compares RB performance vs good and bad run defenses", 
                "metrics": ["rush_yards", "rush_attempts", "yards_per_carry", "rush_tds"],
                "defense_classification": {
                    "good_run_defense": "≤100 rushing yards allowed per game",
                    "bad_run_defense": "≥140 rushing yards allowed per game"
                },
                "interpretation": "Larger differentials suggest players who exploit weak run defenses"
            },
            "weather_impact": {
                "description": "Analyzes performance in different weather conditions",
                "conditions": ["rain", "snow", "wind_15+", "temperature_below_35", "dome_vs_outdoor"],
                "status": "Requires additional weather data scraping implementation"
            }
        },
        "data_sources": {
            "player_stats": "https://www.pro-football-reference.com/players/{player}/gamelog/{year}/",
            "advanced_stats": "https://www.pro-football-reference.com/players/{player}/gamelog/{year}/advanced/",
            "defensive_rankings": "https://www.pro-football-reference.com/years/{year}/opp.htm",
            "weather_data": "Individual game pages (implementation pending)"
        },
        "statistical_considerations": {
            "sample_size": "Minimum 4 games recommended for meaningful analysis",
            "defense_ranking": "Based on yards allowed per game",
            "significance": "Large sample sizes provide more reliable insights",
            "confounding_factors": "Game script, injuries, and other variables may influence results"
        }
    }

async def _run_comprehensive_analysis(positions: List[str], seasons: List[int], analysis_types: List[str]):
    """Background task for comprehensive analysis"""
    try:
        logger.info(f"Starting comprehensive analysis: {positions}, {seasons}, {analysis_types}")
        
        results = player_scraper.scrape_for_matchup_analysis(positions, seasons, analysis_types)
        
        logger.info(f"Comprehensive analysis completed: {len(results.get('players', {}))} positions analyzed")
        
    except Exception as e:
        logger.error(f"Comprehensive analysis failed: {str(e)}")