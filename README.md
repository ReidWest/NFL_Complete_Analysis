# NFL Complete Analysis API

A comprehensive Python FastAPI application that scrapes and analyzes complete NFL data from pro-football-reference.com. Features multi-season analysis (2020-2024), advanced player performance analytics, and matchup dependency analysis for all weeks and seasons.

## Features

### Basic Features (v1)
- 🏈 **Week 3 NFL Data**: Get comprehensive Week 3 game data and standings
- 📊 **Game Scores**: Fetch NFL games for any week and season
- 🏆 **Team Standings**: Retrieve AFC/NFC standings for any season
- 🔍 **Team Search**: Find specific team information

### Enhanced Features (v2) - 2020-2024 Comprehensive Data
- 📈 **Multi-Season Analysis**: Scrape data across 2020-2024 seasons
- 🏟️ **Complete Season Data**: All games, standings, playoffs for any year
- 🎯 **Team Multi-Season**: Track individual teams across multiple years
- 🏆 **Playoff Data**: Dedicated playoff games scraping (weeks 19-22)
- 📊 **Advanced Team Stats**: Points, yards, turnovers, home/away splits
- ⚡ **Background Processing**: Long-running scrapes via background tasks
- 💾 **Data Export**: Automatic JSON file exports for analysis
- 🔧 **Flexible Data Types**: Choose specific data types to scrape

### Player Analysis Features (v3) - Advanced Matchup Analytics
- 🏈 **QB vs Defense Analysis**: Performance vs good/bad pass defenses
- 🏃 **RB vs Defense Analysis**: Yards/efficiency vs good/bad run defenses  
- 📋 **Player Game Logs**: Comprehensive individual game data
- 🛡️ **Defensive Context**: Opponent defense rankings for every game
- 📊 **Performance Differentials**: Quantify matchup dependency
- 🎯 **Advanced Statistics**: Yards after contact, pressure rates, more
- 🌡️ **Weather Analysis**: Performance in different conditions (planned)
- 🔍 **Exploitation Factors**: How much players benefit from weak opponents

### Technical Features
- 🚀 **Fast API**: Built with FastAPI for high performance
- 📝 **Auto Documentation**: Swagger UI and ReDoc included
- 🛡️ **Error Handling**: Robust error handling and logging
- ⚡ **Rate Limited**: Respectful scraping with built-in delays
- 🔄 **Retry Logic**: Automatic retries with exponential backoff

## Project Structure

```
NFL_Complete_Analysis/
├── api/
│   ├── __init__.py
│   └── routes.py              # API route definitions
├── scrapers/
│   ├── __init__.py
│   └── nfl_scraper.py         # NFL data scraping logic
├── utils/
│   ├── __init__.py
│   ├── config.py              # Application configuration
│   └── logger.py              # Logging setup
├── tests/                     # Test directory
├── venv/                      # Virtual environment
├── main.py                    # Application entry point
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone or navigate to the project directory**:
   ```bash
   cd NFL_Complete_Analysis
   ```

2. **Activate the virtual environment**:
   ```bash
   # Windows
   .\\venv\\Scripts\\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables (optional)**:
   ```bash
   # Copy the example file
   copy .env.example .env
   
   # Edit .env with your preferred settings
   ```

## Usage

### Starting the API Server

```bash
python main.py
```

The API will be available at:
- **API Base**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Endpoints

#### Basic API (v1) - Week 3 Focus

##### 1. Health Check
```
GET /health
```
Check if the API is running.

##### 2. Week 3 NFL Data
```
GET /api/v1/nfl/week3?year=2024
```
Get comprehensive Week 3 data including games and standings.

##### 3. Weekly Games
```
GET /api/v1/nfl/games?year=2024&week=3
```
Get NFL games for a specific week.

##### 4. Team Standings
```
GET /api/v1/nfl/standings?year=2024&conference=AFC
```
Get team standings for a specific conference.

##### 5. Team Information
```
GET /api/v1/nfl/team/Patriots?year=2024
```
Get specific team information.

#### Enhanced API (v2) - Comprehensive 2020-2024 Data

##### 1. Comprehensive Multi-Season Scrape
```
GET /api/v2/nfl/comprehensive/all-seasons?seasons=2020,2021,2022,2023,2024
```
Scrape comprehensive NFL data for multiple seasons (background task).

**Response**:
```json
{
  "status": "started",
  "message": "Comprehensive scraping started for seasons: [2020, 2021, 2022, 2023, 2024]",
  "estimated_duration_minutes": 75,
  "data_types": ["season_standings", "weekly_games", "team_schedules", "playoff_games"]
}
```

##### 2. Specific Data Types
```
GET /api/v2/nfl/specific-data?data_types=standings,games&seasons=2023,2024
```
Scrape specific types of data for given seasons.

**Data Types**:
- `standings`: Team standings with records and stats
- `games`: Regular season game results
- `playoffs`: Playoff games (weeks 19-22)
- `team_schedules`: Individual team schedules and stats

##### 3. Complete Season Data
```
GET /api/v2/nfl/seasons/2024/complete
```
Get all available data for a specific season (standings + all games + playoffs).

##### 4. Team Multi-Season Data
```
GET /api/v2/nfl/team/NWE/multi-season?seasons=2020,2021,2022,2023,2024
```
Get comprehensive data for a specific team across multiple seasons.

##### 5. Available Data Options
```
GET /api/v2/nfl/data-options
```
Get all available data types, teams, seasons, and scraping information.

##### 6. Sample URLs
```
GET /api/v2/nfl/sample-urls
```
Get sample pro-football-reference URLs that the scraper targets.

#### Player Analysis API (v3) - Advanced Matchup Analytics

##### 1. Player Game Logs
```
GET /api/v3/players/{player_name}/game-logs?seasons=2023,2024
```
Get comprehensive game logs for a specific player with opponent context.

##### 2. QB vs Defense Analysis
```
GET /api/v3/analysis/qb-vs-defense?quarterbacks=Josh Allen,Patrick Mahomes&seasons=2022,2023,2024
```
Analyze QB performance vs good and bad pass defenses.

**Example Response**:
```json
{
  "status": "success",
  "analysis_type": "QB vs Pass Defense Quality",
  "data": {
    "Josh Allen": {
      "vs_top_10_defense": {"passing_yards": 245, "games": 8},
      "vs_bottom_10_defense": {"passing_yards": 310, "games": 6}
    }
  },
  "insights": {
    "differential_ranking": [
      {"player": "Josh Allen", "yards_differential": 65, "exploitation_factor": 26.5}
    ]
  }
}
```

##### 3. RB vs Defense Analysis
```
GET /api/v3/analysis/rb-vs-defense?running_backs=Derrick Henry,Josh Jacobs&seasons=2022,2023,2024
```
Analyze RB performance vs good and bad run defenses.

##### 4. Comprehensive Player Analysis
```
GET /api/v3/analysis/comprehensive?positions=QB,RB&seasons=2023,2024&analysis_types=vs_defense_quality
```
Background task for multi-position matchup analysis.

##### 5. Analysis Methodology
```
GET /api/v3/analysis/methodology
```
Get detailed information about analysis methods and statistical approaches.

### Example Usage with curl

```bash
# Get Week 3 2024 data
curl "http://localhost:8000/api/v1/nfl/week3?year=2024"

# Get Week 5 2023 games
curl "http://localhost:8000/api/v1/nfl/games?year=2023&week=5"

# Get NFC standings for 2024
curl "http://localhost:8000/api/v1/nfl/standings?year=2024&conference=NFC"

# Search for Bills team info
curl "http://localhost:8000/api/v1/nfl/team/Bills?year=2024"
```

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```bash
# API Configuration
API_HOST=localhost
API_PORT=8000
API_DEBUG=True

# Scraping Configuration
REQUEST_DELAY=1          # Delay between requests (seconds)
MAX_RETRIES=3           # Maximum retry attempts
TIMEOUT=30              # Request timeout (seconds)

# Logging
LOG_LEVEL=INFO          # Logging level
LOG_FILE=app.log        # Log file path (optional)
```

### Scraping Settings

- **REQUEST_DELAY**: Delay between requests to be respectful to pro-football-reference.com
- **MAX_RETRIES**: Number of retry attempts for failed requests
- **TIMEOUT**: HTTP request timeout in seconds

## Data Sources

This API scrapes data from **pro-football-reference.com**, specifically:

- Weekly game scores and results
- Team standings by conference
- Historical NFL data

**Note**: This tool is for educational purposes. Please respect pro-football-reference.com's terms of service and use responsibly.

## Error Handling

The API includes comprehensive error handling:

- **404 Not Found**: When data doesn't exist for the requested parameters
- **400 Bad Request**: For invalid parameters (e.g., invalid conference)
- **500 Internal Server Error**: For scraping failures or other server issues

All errors return JSON with detailed error messages.

## Logging

The application logs all activities including:
- API requests and responses
- Scraping operations
- Errors and warnings

Logs are output to the console by default. Set `LOG_FILE` in `.env` to enable file logging.

## Development

### Running in Development Mode

```bash
# Install in development mode
pip install -e .

# Run with auto-reload
uvicorn main:app --reload --host localhost --port 8000
```

### Testing

```bash
# Run tests (when implemented)
pytest tests/

# Run with coverage
pytest tests/ --cov=.
```

## Troubleshooting

### Common Issues

1. **ImportError**: Make sure the virtual environment is activated and dependencies are installed
2. **Connection Errors**: Check internet connection and pro-football-reference.com availability
3. **Rate Limiting**: Increase `REQUEST_DELAY` if getting blocked
4. **Data Not Found**: Some historical data may not be available on the source website

### Debug Mode

Enable debug mode in `.env`:
```
API_DEBUG=True
LOG_LEVEL=DEBUG
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational purposes. Please respect the terms of service of data sources.

## Contact

For questions or issues, please create an issue in the repository.

---

**Disclaimer**: This tool scrapes publicly available data from pro-football-reference.com. Use responsibly and in accordance with the website's terms of service.