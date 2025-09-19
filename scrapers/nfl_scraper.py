"""
NFL Data Scraper for pro-football-reference.com
Handles scraping of NFL game data, team stats, and player statistics
"""

import requests
import pandas as pd
from bs4 import BeautifulSoup
import time
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass
from urllib.parse import urljoin

from utils.config import settings

logger = logging.getLogger(__name__)

@dataclass
class GameData:
    """Data class for NFL game information"""
    date: str
    away_team: str
    home_team: str
    away_score: int
    home_score: int
    week: int
    season: int

@dataclass
class TeamStats:
    """Data class for team statistics"""
    team: str
    games_played: int
    wins: int
    losses: int
    ties: int
    points_for: int
    points_against: int

class NFLScraper:
    """NFL data scraper for pro-football-reference.com"""
    
    BASE_URL = "https://www.pro-football-reference.com"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def _make_request(self, url: str, max_retries: int = 3) -> Optional[BeautifulSoup]:
        """Make a request with retry logic and rate limiting"""
        for attempt in range(max_retries):
            try:
                logger.info(f"Making request to: {url}")
                time.sleep(settings.REQUEST_DELAY)
                
                response = self.session.get(url, timeout=settings.TIMEOUT)
                response.raise_for_status()
                
                return BeautifulSoup(response.content, 'html.parser')
                
            except requests.RequestException as e:
                logger.warning(f"Request attempt {attempt + 1} failed: {str(e)}")
                if attempt == max_retries - 1:
                    logger.error(f"All requests failed for URL: {url}")
                    return None
                time.sleep(2 ** attempt)  # Exponential backoff
        
        return None
    
    def get_weekly_scores(self, year: int, week: int) -> List[GameData]:
        """
        Scrape weekly NFL scores for a specific week and year
        
        Args:
            year: NFL season year
            week: Week number (1-18 for regular season)
            
        Returns:
            List of GameData objects containing game information
        """
        url = f"{self.BASE_URL}/years/{year}/week_{week}.htm"
        soup = self._make_request(url)
        
        if not soup:
            return []
        
        games = []
        
        # Find the games table
        games_table = soup.find('table', {'id': 'games'})
        if not games_table:
            logger.warning(f"No games table found for {year} week {week}")
            return []
        
        # Parse each game row
        for row in games_table.find('tbody').find_all('tr'):
            if row.get('class') and 'thead' in row.get('class'):
                continue
                
            cells = row.find_all(['td', 'th'])
            if len(cells) < 8:
                continue
            
            try:
                # Extract game data
                date = cells[1].get_text().strip()
                away_team = cells[3].get_text().strip()
                home_team = cells[5].get_text().strip()
                
                # Handle @ symbol for away games
                if away_team.startswith('@'):
                    away_team = away_team[1:].strip()
                
                # Get scores (handle empty cells for future games)
                away_score_text = cells[4].get_text().strip()
                home_score_text = cells[6].get_text().strip()
                
                away_score = int(away_score_text) if away_score_text.isdigit() else 0
                home_score = int(home_score_text) if home_score_text.isdigit() else 0
                
                game = GameData(
                    date=date,
                    away_team=away_team,
                    home_team=home_team,
                    away_score=away_score,
                    home_score=home_score,
                    week=week,
                    season=year
                )
                games.append(game)
                
            except (ValueError, IndexError) as e:
                logger.warning(f"Error parsing game row: {e}")
                continue
        
        logger.info(f"Scraped {len(games)} games for {year} week {week}")
        return games
    
    def get_team_standings(self, year: int, conference: str = "AFC") -> List[TeamStats]:
        """
        Scrape team standings for a specific year and conference
        
        Args:
            year: NFL season year
            conference: "AFC" or "NFC"
            
        Returns:
            List of TeamStats objects
        """
        url = f"{self.BASE_URL}/years/{year}/"
        soup = self._make_request(url)
        
        if not soup:
            return []
        
        standings = []
        
        # Find the standings table for the specified conference
        table_id = f"{conference.lower()}_standings"
        standings_table = soup.find('table', {'id': table_id})
        
        if not standings_table:
            logger.warning(f"No standings table found for {conference} {year}")
            return []
        
        # Parse each team row
        for row in standings_table.find('tbody').find_all('tr'):
            cells = row.find_all(['td', 'th'])
            if len(cells) < 8:
                continue
            
            try:
                team = cells[0].get_text().strip()
                wins = int(cells[1].get_text().strip())
                losses = int(cells[2].get_text().strip())
                ties = int(cells[3].get_text().strip()) if cells[3].get_text().strip() else 0
                
                # Points for and against might be in different positions
                points_for = int(cells[7].get_text().strip()) if len(cells) > 7 else 0
                points_against = int(cells[8].get_text().strip()) if len(cells) > 8 else 0
                
                team_stats = TeamStats(
                    team=team,
                    games_played=wins + losses + ties,
                    wins=wins,
                    losses=losses,
                    ties=ties,
                    points_for=points_for,
                    points_against=points_against
                )
                standings.append(team_stats)
                
            except (ValueError, IndexError) as e:
                logger.warning(f"Error parsing team row: {e}")
                continue
        
        logger.info(f"Scraped standings for {len(standings)} {conference} teams in {year}")
        return standings
    
    def get_week_3_data(self, year: int = 2024) -> Dict:
        """
        Get comprehensive Week 3 NFL data
        
        Args:
            year: NFL season year (default: 2024)
            
        Returns:
            Dictionary containing games, AFC standings, and NFC standings
        """
        logger.info(f"Scraping Week 3 data for {year}")
        
        # Get Week 3 games
        games = self.get_weekly_scores(year, 3)
        
        # Get current standings (after week 3)
        afc_standings = self.get_team_standings(year, "AFC")
        nfc_standings = self.get_team_standings(year, "NFC")
        
        return {
            "games": [game.__dict__ for game in games],
            "afc_standings": [team.__dict__ for team in afc_standings],
            "nfc_standings": [team.__dict__ for team in nfc_standings],
            "metadata": {
                "scraped_at": pd.Timestamp.now().isoformat(),
                "year": year,
                "week": 3,
                "total_games": len(games),
                "total_teams": len(afc_standings) + len(nfc_standings)
            }
        }