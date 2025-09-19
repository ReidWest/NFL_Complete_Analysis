"""
Enhanced NFL Data Scraper for comprehensive 2020-2024 data collection
Handles multiple data types from pro-football-reference.com
"""

import requests
import pandas as pd
from bs4 import BeautifulSoup
import time
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from urllib.parse import urljoin
import json
import os
from datetime import datetime

from utils.config import settings

logger = logging.getLogger(__name__)

@dataclass
class GameData:
    """Data class for NFL game information"""
    date: str
    week: int
    season: int
    away_team: str
    home_team: str
    away_score: int
    home_score: int
    overtime: bool = False
    weather: str = ""
    attendance: int = 0

@dataclass
class TeamSeasonStats:
    """Data class for team season statistics"""
    team: str
    season: int
    wins: int
    losses: int
    ties: int
    points_for: int
    points_against: int
    strength_of_schedule: float = 0.0
    simple_rating_system: float = 0.0
    offensive_ranking: int = 0
    defensive_ranking: int = 0

@dataclass
class TeamGameStats:
    """Data class for team game-level statistics"""
    team: str
    opponent: str
    date: str
    week: int
    season: int
    home_away: str
    result: str
    points: int
    points_allowed: int
    total_yards: int
    passing_yards: int
    rushing_yards: int
    turnovers: int

class EnhancedNFLScraper:
    """Enhanced NFL data scraper for comprehensive data collection"""
    
    BASE_URL = "https://www.pro-football-reference.com"
    SEASONS = list(range(2020, 2025))  # 2020-2024
    WEEKS = list(range(1, 23))  # Weeks 1-22 (including playoffs)
    
    # NFL team abbreviations
    TEAMS = [
        'ARI', 'ATL', 'BAL', 'BUF', 'CAR', 'CHI', 'CIN', 'CLE',
        'DAL', 'DEN', 'DET', 'GNB', 'HOU', 'IND', 'JAX', 'KAN',
        'LVR', 'LAC', 'LAR', 'MIA', 'MIN', 'NWE', 'NOR', 'NYG',
        'NYJ', 'PHI', 'PIT', 'SFO', 'SEA', 'TAM', 'TEN', 'WAS'
    ]
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Create data directory
        self.data_dir = "scraped_data"
        os.makedirs(self.data_dir, exist_ok=True)
    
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
                time.sleep(2 ** attempt)
        
        return None
    
    def _save_data(self, data: List[dict], filename: str):
        """Save data to JSON file"""
        filepath = os.path.join(self.data_dir, f"{filename}.json")
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        logger.info(f"Saved {len(data)} records to {filepath}")
    
    def scrape_season_standings(self, year: int) -> Tuple[List[TeamSeasonStats], List[TeamSeasonStats]]:
        """
        Scrape complete season standings for both conferences
        
        Args:
            year: NFL season year
            
        Returns:
            Tuple of (AFC standings, NFC standings)
        """
        url = f"{self.BASE_URL}/years/{year}/"
        soup = self._make_request(url)
        
        if not soup:
            return [], []
        
        afc_standings = self._parse_standings(soup, "afc", year)
        nfc_standings = self._parse_standings(soup, "nfc", year)
        
        return afc_standings, nfc_standings
    
    def _parse_standings(self, soup: BeautifulSoup, conference: str, year: int) -> List[TeamSeasonStats]:
        """Parse standings table for a specific conference"""
        table_id = f"{conference}_standings"
        standings_table = soup.find('table', {'id': table_id})
        
        if not standings_table:
            logger.warning(f"No {conference.upper()} standings table found for {year}")
            return []
        
        standings = []
        for row in standings_table.find('tbody').find_all('tr'):
            cells = row.find_all(['td', 'th'])
            if len(cells) < 8:
                continue
            
            try:
                team_stats = TeamSeasonStats(
                    team=cells[0].get_text().strip(),
                    season=year,
                    wins=int(cells[1].get_text().strip()),
                    losses=int(cells[2].get_text().strip()),
                    ties=int(cells[3].get_text().strip()) if cells[3].get_text().strip() else 0,
                    points_for=int(cells[7].get_text().strip()) if len(cells) > 7 and cells[7].get_text().strip() else 0,
                    points_against=int(cells[8].get_text().strip()) if len(cells) > 8 and cells[8].get_text().strip() else 0,
                    strength_of_schedule=float(cells[9].get_text().strip()) if len(cells) > 9 and cells[9].get_text().strip() else 0.0,
                    simple_rating_system=float(cells[10].get_text().strip()) if len(cells) > 10 and cells[10].get_text().strip() else 0.0
                )
                standings.append(team_stats)
                
            except (ValueError, IndexError) as e:
                logger.warning(f"Error parsing {conference.upper()} standings row: {e}")
                continue
        
        logger.info(f"Scraped {len(standings)} {conference.upper()} teams for {year}")
        return standings
    
    def scrape_weekly_games(self, year: int, week: int) -> List[GameData]:
        """
        Scrape all games for a specific week with enhanced data
        
        Args:
            year: NFL season year
            week: Week number
            
        Returns:
            List of GameData objects
        """
        url = f"{self.BASE_URL}/years/{year}/week_{week}.htm"
        soup = self._make_request(url)
        
        if not soup:
            return []
        
        games_table = soup.find('table', {'id': 'games'})
        if not games_table:
            logger.warning(f"No games table found for {year} week {week}")
            return []
        
        games = []
        for row in games_table.find('tbody').find_all('tr'):
            if row.get('class') and 'thead' in row.get('class'):
                continue
                
            cells = row.find_all(['td', 'th'])
            if len(cells) < 8:
                continue
            
            try:
                # Basic game data
                date = cells[1].get_text().strip()
                away_team = cells[3].get_text().strip()
                home_team = cells[5].get_text().strip()
                
                # Handle @ symbol
                if away_team.startswith('@'):
                    away_team = away_team[1:].strip()
                
                # Scores
                away_score_text = cells[4].get_text().strip()
                home_score_text = cells[6].get_text().strip()
                
                away_score = int(away_score_text) if away_score_text.isdigit() else 0
                home_score = int(home_score_text) if home_score_text.isdigit() else 0
                
                # Additional data
                overtime = 'OT' in cells[6].get_text() if len(cells) > 6 else False
                
                game = GameData(
                    date=date,
                    week=week,
                    season=year,
                    away_team=away_team,
                    home_team=home_team,
                    away_score=away_score,
                    home_score=home_score,
                    overtime=overtime
                )
                games.append(game)
                
            except (ValueError, IndexError) as e:
                logger.warning(f"Error parsing game row for {year} week {week}: {e}")
                continue
        
        logger.info(f"Scraped {len(games)} games for {year} week {week}")
        return games
    
    def scrape_team_schedule(self, team: str, year: int) -> List[TeamGameStats]:
        """
        Scrape complete schedule and stats for a specific team
        
        Args:
            team: Team abbreviation (e.g., 'NWE', 'DAL')
            year: NFL season year
            
        Returns:
            List of TeamGameStats objects
        """
        url = f"{self.BASE_URL}/teams/{team.lower()}/{year}.htm"
        soup = self._make_request(url)
        
        if not soup:
            return []
        
        # Find games table
        games_table = soup.find('table', {'id': 'games'})
        if not games_table:
            logger.warning(f"No games table found for {team} {year}")
            return []
        
        team_games = []
        for row in games_table.find('tbody').find_all('tr'):
            cells = row.find_all(['td', 'th'])
            if len(cells) < 10:
                continue
            
            try:
                week_text = cells[0].get_text().strip()
                if not week_text.isdigit():
                    continue
                
                game_stats = TeamGameStats(
                    team=team,
                    opponent=cells[4].get_text().strip(),
                    date=cells[1].get_text().strip(),
                    week=int(week_text),
                    season=year,
                    home_away='Home' if cells[3].get_text().strip() == '' else 'Away',
                    result=cells[5].get_text().strip(),
                    points=int(cells[8].get_text().strip()) if cells[8].get_text().strip().isdigit() else 0,
                    points_allowed=int(cells[9].get_text().strip()) if cells[9].get_text().strip().isdigit() else 0,
                    total_yards=int(cells[10].get_text().strip()) if len(cells) > 10 and cells[10].get_text().strip().isdigit() else 0,
                    passing_yards=int(cells[11].get_text().strip()) if len(cells) > 11 and cells[11].get_text().strip().isdigit() else 0,
                    rushing_yards=int(cells[12].get_text().strip()) if len(cells) > 12 and cells[12].get_text().strip().isdigit() else 0,
                    turnovers=int(cells[13].get_text().strip()) if len(cells) > 13 and cells[13].get_text().strip().isdigit() else 0
                )
                team_games.append(game_stats)
                
            except (ValueError, IndexError) as e:
                logger.warning(f"Error parsing team game for {team} {year}: {e}")
                continue
        
        logger.info(f"Scraped {len(team_games)} games for {team} {year}")
        return team_games
    
    def scrape_all_seasons_data(self, seasons: List[int] = None) -> Dict:
        """
        Scrape comprehensive data for multiple seasons (2020-2024 by default)
        
        Args:
            seasons: List of seasons to scrape (defaults to 2020-2024)
            
        Returns:
            Dictionary containing all scraped data
        """
        if seasons is None:
            seasons = self.SEASONS
        
        logger.info(f"Starting comprehensive scrape for seasons: {seasons}")
        start_time = datetime.now()
        
        all_data = {
            "standings": {"afc": [], "nfc": []},
            "games": [],
            "team_schedules": {},
            "metadata": {
                "scraped_at": start_time.isoformat(),
                "seasons": seasons,
                "total_seasons": len(seasons)
            }
        }
        
        # Scrape season standings
        for year in seasons:
            logger.info(f"Scraping standings for {year}...")
            afc_standings, nfc_standings = self.scrape_season_standings(year)
            
            all_data["standings"]["afc"].extend([asdict(team) for team in afc_standings])
            all_data["standings"]["nfc"].extend([asdict(team) for team in nfc_standings])
        
        # Scrape weekly games
        for year in seasons:
            logger.info(f"Scraping games for {year}...")
            for week in range(1, 19):  # Regular season weeks
                games = self.scrape_weekly_games(year, week)
                all_data["games"].extend([asdict(game) for game in games])
        
        # Scrape team schedules (sample - this would be extensive)
        sample_teams = ['NWE', 'DAL', 'GNB', 'PIT']  # Sample teams
        for team in sample_teams:
            all_data["team_schedules"][team] = []
            for year in seasons:
                logger.info(f"Scraping schedule for {team} {year}...")
                team_games = self.scrape_team_schedule(team, year)
                all_data["team_schedules"][team].extend([asdict(game) for game in team_games])
        
        # Save all data
        self._save_data(all_data["standings"]["afc"], "afc_standings_2020_2024")
        self._save_data(all_data["standings"]["nfc"], "nfc_standings_2020_2024")
        self._save_data(all_data["games"], "all_games_2020_2024")
        
        for team, games in all_data["team_schedules"].items():
            self._save_data(games, f"{team}_schedule_2020_2024")
        
        # Summary statistics
        end_time = datetime.now()
        duration = end_time - start_time
        
        all_data["metadata"].update({
            "completed_at": end_time.isoformat(),
            "duration_seconds": duration.total_seconds(),
            "total_games": len(all_data["games"]),
            "total_team_records": len(all_data["standings"]["afc"]) + len(all_data["standings"]["nfc"])
        })
        
        logger.info(f"Comprehensive scrape completed in {duration}")
        logger.info(f"Total games scraped: {len(all_data['games'])}")
        logger.info(f"Total team season records: {all_data['metadata']['total_team_records']}")
        
        return all_data
    
    def scrape_specific_data_types(self, data_types: List[str], seasons: List[int]) -> Dict:
        """
        Scrape specific types of data for given seasons
        
        Args:
            data_types: List of data types to scrape
                       Options: ['standings', 'games', 'team_schedules', 'playoffs']
            seasons: List of seasons to scrape
            
        Returns:
            Dictionary containing requested data
        """
        logger.info(f"Scraping data types {data_types} for seasons {seasons}")
        
        result = {"metadata": {"scraped_at": datetime.now().isoformat()}}
        
        if 'standings' in data_types:
            result['standings'] = {"afc": [], "nfc": []}
            for year in seasons:
                afc, nfc = self.scrape_season_standings(year)
                result['standings']['afc'].extend([asdict(team) for team in afc])
                result['standings']['nfc'].extend([asdict(team) for team in nfc])
        
        if 'games' in data_types:
            result['games'] = []
            for year in seasons:
                for week in range(1, 19):  # Regular season
                    games = self.scrape_weekly_games(year, week)
                    result['games'].extend([asdict(game) for game in games])
        
        if 'playoffs' in data_types:
            result['playoff_games'] = []
            for year in seasons:
                for week in range(19, 23):  # Playoff weeks
                    games = self.scrape_weekly_games(year, week)
                    result['playoff_games'].extend([asdict(game) for game in games])
        
        return result