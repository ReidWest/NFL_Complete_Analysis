"""
Advanced Player Data Scraper for NFL Performance Analysis
Scrapes comprehensive player statistics, advanced metrics, and matchup data
"""

import requests
import pandas as pd
from bs4 import BeautifulSoup
import time
import logging
import re
from typing import Dict, List, Optional, Tuple, Union
from dataclasses import dataclass, asdict
import json
import os
from datetime import datetime
from urllib.parse import urljoin

from utils.config import settings

logger = logging.getLogger(__name__)

@dataclass
class PlayerGameLog:
    """Comprehensive player game log data"""
    player_name: str
    player_id: str
    position: str
    team: str
    opponent: str
    date: str
    week: int
    season: int
    home_away: str
    result: str
    
    # Weather/Environmental
    weather_conditions: str = ""
    temperature: Optional[int] = None
    wind_speed: Optional[int] = None
    dome_game: bool = False
    
    # Basic Stats (Position Specific)
    basic_stats: Dict = None
    
    # Advanced Stats
    advanced_stats: Dict = None
    
    # Opponent Context
    opponent_defense_ranking: Dict = None
    
    # Game Context
    game_context: Dict = None

@dataclass
class QBStats:
    """Quarterback statistics"""
    # Basic
    completions: int = 0
    attempts: int = 0
    passing_yards: int = 0
    passing_tds: int = 0
    interceptions: int = 0
    passer_rating: float = 0.0
    rush_attempts: int = 0
    rush_yards: int = 0
    rush_tds: int = 0
    
    # Advanced
    completion_pct_above_expectation: float = 0.0
    air_yards_per_attempt: float = 0.0
    yards_after_catch_per_completion: float = 0.0
    time_to_throw: float = 0.0
    pressure_rate_faced: float = 0.0
    sack_rate_when_pressured: float = 0.0
    deep_ball_completion_pct: float = 0.0
    red_zone_passer_rating: float = 0.0
    third_down_conversion_rate: float = 0.0
    epa_per_play: float = 0.0

@dataclass
class RBStats:
    """Running back statistics"""
    # Basic
    rush_attempts: int = 0
    rush_yards: int = 0
    rush_tds: int = 0
    receptions: int = 0
    receiving_yards: int = 0
    receiving_tds: int = 0
    targets: int = 0
    
    # Advanced
    yards_before_contact_per_attempt: float = 0.0
    yards_after_contact_per_attempt: float = 0.0
    broken_tackles: int = 0
    success_rate: float = 0.0
    goal_line_attempts: int = 0
    goal_line_tds: int = 0
    short_yardage_success_rate: float = 0.0
    first_down_rate: float = 0.0
    epa_per_rush: float = 0.0

@dataclass
class WRStats:
    """Wide receiver/Tight end statistics"""
    # Basic
    targets: int = 0
    receptions: int = 0
    receiving_yards: int = 0
    receiving_tds: int = 0
    longest_reception: int = 0
    
    # Advanced
    target_share: float = 0.0
    air_yards_per_target: float = 0.0
    yards_after_catch: int = 0
    yards_after_catch_per_reception: float = 0.0
    average_separation: float = 0.0
    contested_catch_rate: float = 0.0
    drop_rate: float = 0.0
    red_zone_targets: int = 0
    slot_rate: float = 0.0
    deep_target_rate: float = 0.0

class PlayerAdvancedScraper:
    """Advanced NFL player data scraper with comprehensive analytics"""
    
    BASE_URL = "https://www.pro-football-reference.com"
    SEASONS = list(range(2020, 2025))
    
    # Position mappings
    POSITIONS = {
        'QB': 'quarterback',
        'RB': 'running_back', 
        'WR': 'wide_receiver',
        'TE': 'tight_end',
        'K': 'kicker',
        'DEF': 'defense'
    }
    
    def __init__(self, config: Dict = None):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
        # Configuration
        self.config = config or {
            'data_scope': 'comprehensive',
            'seasons': self.SEASONS,
            'min_games': 4,
            'include_playoffs': True,
            'weather_detail': 'full',
            'opponent_context': 'full',
            'export_format': ['json', 'csv'],
            'analysis_ready': True
        }
        
        # Create data directories
        self.data_dir = "player_data"
        self.analysis_dir = "analysis_results"
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.analysis_dir, exist_ok=True)
        
        # Cache for defensive rankings
        self.defensive_rankings_cache = {}
    
    def _make_request(self, url: str, max_retries: int = 3) -> Optional[BeautifulSoup]:
        """Make request with retry logic and rate limiting"""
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
    
    def _save_data(self, data: Union[Dict, List], filename: str, format_type: str = 'json'):
        """Save data in specified format"""
        if format_type == 'json':
            filepath = os.path.join(self.data_dir, f"{filename}.json")
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        elif format_type == 'csv' and isinstance(data, list):
            filepath = os.path.join(self.data_dir, f"{filename}.csv")
            df = pd.DataFrame(data)
            df.to_csv(filepath, index=False)
        
        logger.info(f"Saved data to {filepath}")
    
    def find_player_id(self, player_name: str) -> Optional[str]:
        """Find player ID from name"""
        # Search pro-football-reference for player
        search_url = f"{self.BASE_URL}/search/search.fcgi?search={player_name.replace(' ', '+')}"
        soup = self._make_request(search_url)
        
        if not soup:
            return None
        
        # Extract player ID from search results
        player_links = soup.find_all('a', href=re.compile(r'/players/[A-Z]/[A-Za-z]+\d+\.htm'))
        
        for link in player_links:
            if player_name.lower() in link.get_text().lower():
                href = link.get('href')
                # Extract player ID from URL: /players/A/AlleJo02.htm
                player_id = href.split('/')[-1].replace('.htm', '')
                return player_id
        
        return None
    
    def get_defensive_rankings(self, year: int) -> Dict:
        """Get defensive rankings for a season"""
        if year in self.defensive_rankings_cache:
            return self.defensive_rankings_cache[year]
        
        url = f"{self.BASE_URL}/years/{year}/opp.htm"
        soup = self._make_request(url)
        
        if not soup:
            return {}
        
        rankings = {}
        
        # Find team defense table
        defense_table = soup.find('table', {'id': 'team_stats'})
        if defense_table:
            for i, row in enumerate(defense_table.find('tbody').find_all('tr'), 1):
                cells = row.find_all('td')
                if len(cells) >= 10:
                    team = cells[0].get_text().strip()
                    rankings[team] = {
                        'overall_rank': i,
                        'total_yards_allowed': int(cells[4].get_text().strip()) if cells[4].get_text().strip().isdigit() else 0,
                        'pass_yards_allowed': int(cells[5].get_text().strip()) if cells[5].get_text().strip().isdigit() else 0,
                        'rush_yards_allowed': int(cells[6].get_text().strip()) if cells[6].get_text().strip().isdigit() else 0,
                        'points_allowed': int(cells[7].get_text().strip()) if cells[7].get_text().strip().isdigit() else 0
                    }
        
        self.defensive_rankings_cache[year] = rankings
        return rankings
    
    def scrape_player_game_logs(self, player_name: str, seasons: List[int]) -> List[PlayerGameLog]:
        """Scrape comprehensive game logs for a player"""
        player_id = self.find_player_id(player_name)
        if not player_id:
            logger.error(f"Could not find player ID for {player_name}")
            return []
        
        all_game_logs = []
        
        for season in seasons:
            logger.info(f"Scraping {player_name} game logs for {season}")
            
            # Basic game log
            basic_url = f"{self.BASE_URL}/players/{player_id[0]}/{player_id}/gamelog/{season}/"
            basic_soup = self._make_request(basic_url)
            
            # Advanced game log (if available)
            advanced_url = f"{self.BASE_URL}/players/{player_id[0]}/{player_id}/gamelog/{season}/advanced/"
            advanced_soup = self._make_request(advanced_url)
            
            if not basic_soup:
                continue
            
            # Get defensive rankings for this season
            def_rankings = self.get_defensive_rankings(season)
            
            # Parse game logs
            game_logs = self._parse_player_game_logs(
                basic_soup, advanced_soup, player_name, player_id, season, def_rankings
            )
            all_game_logs.extend(game_logs)
        
        return all_game_logs
    
    def _parse_player_game_logs(self, basic_soup: BeautifulSoup, advanced_soup: Optional[BeautifulSoup], 
                               player_name: str, player_id: str, season: int, 
                               def_rankings: Dict) -> List[PlayerGameLog]:
        """Parse player game logs from HTML"""
        game_logs = []
        
        # Find the stats table
        stats_table = basic_soup.find('table', {'id': 'stats'})
        if not stats_table:
            return []
        
        # Determine position from table headers
        headers = [th.get_text().strip() for th in stats_table.find('thead').find_all('th')]
        position = self._determine_position(headers)
        
        for row in stats_table.find('tbody').find_all('tr'):
            if 'thead' in (row.get('class') or []):
                continue
            
            cells = row.find_all(['td', 'th'])
            if len(cells) < 10:
                continue
            
            try:
                # Basic game info
                week_text = cells[1].get_text().strip()
                if not week_text.isdigit():
                    continue
                
                week = int(week_text)
                date = cells[2].get_text().strip()
                team = cells[3].get_text().strip()
                home_away = 'Home' if cells[4].get_text().strip() == '' else 'Away'
                opponent = cells[5].get_text().strip().replace('@', '').strip()
                result = cells[6].get_text().strip()
                
                # Parse basic stats based on position
                basic_stats = self._parse_basic_stats(cells, position)
                
                # Get opponent defense ranking
                opponent_ranking = def_rankings.get(opponent, {})
                
                # Create game log entry
                game_log = PlayerGameLog(
                    player_name=player_name,
                    player_id=player_id,
                    position=position,
                    team=team,
                    opponent=opponent,
                    date=date,
                    week=week,
                    season=season,
                    home_away=home_away,
                    result=result,
                    basic_stats=basic_stats,
                    opponent_defense_ranking=opponent_ranking
                )
                
                # Add weather data if available
                game_log = self._add_weather_data(game_log)
                
                # Add advanced stats if available
                if advanced_soup:
                    game_log.advanced_stats = self._parse_advanced_stats(advanced_soup, week, position)
                
                game_logs.append(game_log)
                
            except (ValueError, IndexError) as e:
                logger.warning(f"Error parsing game log row: {e}")
                continue
        
        return game_logs
    
    def _determine_position(self, headers: List[str]) -> str:
        """Determine player position from table headers"""
        if 'Pass Yds' in headers or 'Cmp' in headers:
            return 'QB'
        elif 'Rush Yds' in headers and 'Rec' in headers:
            return 'RB'
        elif 'Tgt' in headers or 'Rec Yds' in headers:
            return 'WR'  # Could be WR or TE
        else:
            return 'UNKNOWN'
    
    def _parse_basic_stats(self, cells: List, position: str) -> Dict:
        """Parse basic stats based on position"""
        stats = {}
        
        try:
            if position == 'QB':
                # QB stats parsing
                stats = {
                    'completions': int(cells[7].get_text().strip()) if cells[7].get_text().strip().isdigit() else 0,
                    'attempts': int(cells[8].get_text().strip()) if cells[8].get_text().strip().isdigit() else 0,
                    'passing_yards': int(cells[9].get_text().strip()) if cells[9].get_text().strip().isdigit() else 0,
                    'passing_tds': int(cells[10].get_text().strip()) if cells[10].get_text().strip().isdigit() else 0,
                    'interceptions': int(cells[11].get_text().strip()) if cells[11].get_text().strip().isdigit() else 0,
                    'passer_rating': float(cells[12].get_text().strip()) if cells[12].get_text().strip().replace('.','').isdigit() else 0.0
                }
            
            elif position == 'RB':
                # RB stats parsing
                stats = {
                    'rush_attempts': int(cells[7].get_text().strip()) if cells[7].get_text().strip().isdigit() else 0,
                    'rush_yards': int(cells[8].get_text().strip()) if cells[8].get_text().strip().isdigit() else 0,
                    'rush_tds': int(cells[9].get_text().strip()) if cells[9].get_text().strip().isdigit() else 0,
                    'targets': int(cells[10].get_text().strip()) if len(cells) > 10 and cells[10].get_text().strip().isdigit() else 0,
                    'receptions': int(cells[11].get_text().strip()) if len(cells) > 11 and cells[11].get_text().strip().isdigit() else 0,
                    'receiving_yards': int(cells[12].get_text().strip()) if len(cells) > 12 and cells[12].get_text().strip().isdigit() else 0,
                    'receiving_tds': int(cells[13].get_text().strip()) if len(cells) > 13 and cells[13].get_text().strip().isdigit() else 0
                }
            
            elif position in ['WR', 'TE']:
                # WR/TE stats parsing
                stats = {
                    'targets': int(cells[7].get_text().strip()) if cells[7].get_text().strip().isdigit() else 0,
                    'receptions': int(cells[8].get_text().strip()) if cells[8].get_text().strip().isdigit() else 0,
                    'receiving_yards': int(cells[9].get_text().strip()) if cells[9].get_text().strip().isdigit() else 0,
                    'receiving_tds': int(cells[10].get_text().strip()) if cells[10].get_text().strip().isdigit() else 0,
                    'longest_reception': int(cells[11].get_text().strip()) if len(cells) > 11 and cells[11].get_text().strip().isdigit() else 0
                }
        
        except (ValueError, IndexError) as e:
            logger.warning(f"Error parsing basic stats: {e}")
        
        return stats
    
    def _parse_advanced_stats(self, advanced_soup: BeautifulSoup, week: int, position: str) -> Dict:
        """Parse advanced statistics from advanced stats page"""
        # This would parse advanced metrics from the advanced stats table
        # Implementation would depend on specific table structure
        return {}
    
    def _add_weather_data(self, game_log: PlayerGameLog) -> PlayerGameLog:
        """Add weather data to game log (placeholder implementation)"""
        # This would scrape weather data from individual game pages
        # For now, return as-is
        return game_log
    
    def analyze_qb_vs_defense(self, qbs: List[str], seasons: List[int]) -> Dict:
        """Analyze QB performance vs different defense qualities"""
        logger.info(f"Analyzing QB performance vs defense for {qbs}")
        
        analysis_results = {}
        
        for qb in qbs:
            logger.info(f"Analyzing {qb}")
            game_logs = self.scrape_player_game_logs(qb, seasons)
            
            if not game_logs:
                continue
            
            # Categorize opponents by defense quality
            top_10_games = []
            bottom_10_games = []
            
            for game in game_logs:
                if not game.opponent_defense_ranking:
                    continue
                
                defense_rank = game.opponent_defense_ranking.get('overall_rank', 16)
                if defense_rank <= 10:
                    top_10_games.append(game)
                elif defense_rank >= 23:
                    bottom_10_games.append(game)
            
            # Calculate performance metrics
            analysis_results[qb] = {
                'vs_top_10_defense': self._calculate_qb_averages(top_10_games),
                'vs_bottom_10_defense': self._calculate_qb_averages(bottom_10_games),
                'total_games': len(game_logs),
                'top_10_games': len(top_10_games),
                'bottom_10_games': len(bottom_10_games)
            }
        
        # Save results
        self._save_data(analysis_results, 'qb_vs_defense_analysis')
        return analysis_results
    
    def analyze_rb_vs_defense(self, rbs: List[str], seasons: List[int]) -> Dict:
        """Analyze RB performance vs different run defense qualities"""
        logger.info(f"Analyzing RB performance vs run defense for {rbs}")
        
        analysis_results = {}
        
        for rb in rbs:
            logger.info(f"Analyzing {rb}")
            game_logs = self.scrape_player_game_logs(rb, seasons)
            
            if not game_logs:
                continue
            
            # Categorize by run defense quality
            good_run_d = []
            bad_run_d = []
            
            for game in game_logs:
                if not game.opponent_defense_ranking:
                    continue
                
                rush_yards_allowed = game.opponent_defense_ranking.get('rush_yards_allowed', 125)
                if rush_yards_allowed <= 100:  # Good run defense
                    good_run_d.append(game)
                elif rush_yards_allowed >= 140:  # Bad run defense
                    bad_run_d.append(game)
            
            analysis_results[rb] = {
                'vs_good_run_defense': self._calculate_rb_averages(good_run_d),
                'vs_bad_run_defense': self._calculate_rb_averages(bad_run_d),
                'performance_differential': self._calculate_rb_differential(good_run_d, bad_run_d)
            }
        
        self._save_data(analysis_results, 'rb_vs_defense_analysis')
        return analysis_results
    
    def analyze_weather_impact(self, players: List[str], seasons: List[int]) -> Dict:
        """Analyze player performance in different weather conditions"""
        logger.info(f"Analyzing weather impact for {players}")
        
        # This would analyze performance in different weather conditions
        # Implementation would require weather data scraping
        return {}
    
    def _calculate_qb_averages(self, games: List[PlayerGameLog]) -> Dict:
        """Calculate average QB stats for a set of games"""
        if not games:
            return {}
        
        total_stats = {
            'passing_yards': 0,
            'passing_tds': 0,
            'interceptions': 0,
            'passer_rating': 0,
            'completions': 0,
            'attempts': 0
        }
        
        valid_games = 0
        for game in games:
            if game.basic_stats:
                for stat, value in total_stats.items():
                    total_stats[stat] += game.basic_stats.get(stat, 0)
                valid_games += 1
        
        if valid_games == 0:
            return {}
        
        # Calculate averages
        averages = {stat: round(total / valid_games, 2) for stat, total in total_stats.items()}
        averages['games'] = valid_games
        
        return averages
    
    def _calculate_rb_averages(self, games: List[PlayerGameLog]) -> Dict:
        """Calculate average RB stats for a set of games"""
        if not games:
            return {}
        
        total_stats = {
            'rush_attempts': 0,
            'rush_yards': 0,
            'rush_tds': 0,
            'receptions': 0,
            'receiving_yards': 0,
            'receiving_tds': 0
        }
        
        valid_games = 0
        for game in games:
            if game.basic_stats:
                for stat, value in total_stats.items():
                    total_stats[stat] += game.basic_stats.get(stat, 0)
                valid_games += 1
        
        if valid_games == 0:
            return {}
        
        averages = {stat: round(total / valid_games, 2) for stat, total in total_stats.items()}
        averages['games'] = valid_games
        averages['yards_per_carry'] = round(averages['rush_yards'] / averages['rush_attempts'], 2) if averages['rush_attempts'] > 0 else 0
        
        return averages
    
    def _calculate_rb_differential(self, good_defense: List, bad_defense: List) -> Dict:
        """Calculate performance differential between good and bad run defenses"""
        good_avg = self._calculate_rb_averages(good_defense)
        bad_avg = self._calculate_rb_averages(bad_defense)
        
        if not good_avg or not bad_avg:
            return {}
        
        return {
            'yards_differential': round(bad_avg.get('rush_yards', 0) - good_avg.get('rush_yards', 0), 2),
            'ypc_differential': round(bad_avg.get('yards_per_carry', 0) - good_avg.get('yards_per_carry', 0), 2),
            'td_differential': round(bad_avg.get('rush_tds', 0) - good_avg.get('rush_tds', 0), 2)
        }
    
    def scrape_for_matchup_analysis(self, positions: List[str], seasons: List[int], 
                                  analysis_types: List[str]) -> Dict:
        """Comprehensive scraping for matchup analysis"""
        logger.info(f"Starting comprehensive matchup analysis for {positions}")
        
        results = {
            'metadata': {
                'scraped_at': datetime.now().isoformat(),
                'positions': positions,
                'seasons': seasons,
                'analysis_types': analysis_types
            },
            'players': {}
        }
        
        # Get top players by position for analysis
        top_players = self._get_top_players_by_position(positions, seasons)
        
        for position, players in top_players.items():
            results['players'][position] = {}
            
            for player in players[:10]:  # Top 10 per position
                logger.info(f"Scraping {player} ({position})")
                
                game_logs = self.scrape_player_game_logs(player, seasons)
                results['players'][position][player] = {
                    'game_logs': [asdict(log) for log in game_logs],
                    'total_games': len(game_logs)
                }
        
        # Perform requested analyses
        if 'vs_defense_quality' in analysis_types:
            if 'QB' in positions:
                qb_analysis = self.analyze_qb_vs_defense(
                    list(results['players'].get('QB', {}).keys()), seasons
                )
                results['qb_vs_defense'] = qb_analysis
            
            if 'RB' in positions:
                rb_analysis = self.analyze_rb_vs_defense(
                    list(results['players'].get('RB', {}).keys()), seasons
                )
                results['rb_vs_defense'] = rb_analysis
        
        # Save comprehensive results
        self._save_data(results, 'comprehensive_matchup_analysis')
        
        return results
    
    def _get_top_players_by_position(self, positions: List[str], seasons: List[int]) -> Dict:
        """Get top players by position (placeholder implementation)"""
        # This would scrape season leaders by position
        # For now, return sample players
        return {
            'QB': ['Josh Allen', 'Lamar Jackson', 'Patrick Mahomes', 'Joe Burrow', 'Dak Prescott'],
            'RB': ['Derrick Henry', 'Josh Jacobs', 'Nick Chubb', 'Jonathan Taylor', 'Austin Ekeler'],
            'WR': ['Tyreek Hill', 'Davante Adams', 'Cooper Kupp', 'Stefon Diggs', 'DeAndre Hopkins'],
            'TE': ['Travis Kelce', 'Mark Andrews', 'George Kittle', 'T.J. Hockenson', 'Darren Waller']
        }