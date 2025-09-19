#!/usr/bin/env python3
"""
Demonstration script for comprehensive NFL data scraping (2020-2024)
Shows all available data scraping options and capabilities
"""

import sys
import os
import logging
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrapers.enhanced_nfl_scraper import EnhancedNFLScraper
from utils.logger import setup_logger

def main():
    """Demonstrate all scraping capabilities"""
    
    # Setup logging
    logger = setup_logger(__name__)
    logger.info("Starting NFL Data Scraping Demo")
    
    # Initialize enhanced scraper
    scraper = EnhancedNFLScraper()
    
    print("🏈 NFL Data Scraping Demo - All Available Options")
    print("=" * 60)
    
    # Show available options
    print("\n📋 AVAILABLE DATA TYPES:")
    print("1. Season Standings (AFC/NFC)")
    print("2. Weekly Games (Regular Season)")
    print("3. Playoff Games") 
    print("4. Team Schedules (Individual Teams)")
    print("5. Multi-Season Comprehensive Data")
    
    print(f"\n🎯 AVAILABLE SEASONS: 2020-2024")
    print(f"📊 NFL TEAMS: {len(scraper.TEAMS)} total")
    print(f"   {', '.join(scraper.TEAMS[:10])}... (and {len(scraper.TEAMS)-10} more)")
    
    # Demo each scraping capability
    demo_options = {
        "1": demo_season_standings,
        "2": demo_weekly_games, 
        "3": demo_team_schedule,
        "4": demo_specific_data_types,
        "5": demo_comprehensive_scrape,
        "urls": show_sample_urls,
        "all": run_all_demos
    }
    
    print(f"\n🚀 DEMO OPTIONS:")
    print("1. Demo Season Standings (2024)")
    print("2. Demo Weekly Games (2024 Week 3)")
    print("3. Demo Team Schedule (Patriots 2024)")
    print("4. Demo Specific Data Types")
    print("5. Demo Mini Comprehensive Scrape (2023-2024)")
    print("urls. Show Sample URLs")
    print("all. Run All Demos")
    print("q. Quit")
    
    while True:
        choice = input("\n💡 Choose a demo option (1-5, urls, all, q): ").strip().lower()
        
        if choice == 'q':
            break
        elif choice in demo_options:
            try:
                print(f"\n⏳ Running demo: {choice}")
                demo_options[choice](scraper, logger)
                print(f"✅ Demo {choice} completed!")
            except Exception as e:
                logger.error(f"Demo {choice} failed: {str(e)}")
                print(f"❌ Demo {choice} failed: {str(e)}")
        else:
            print("❌ Invalid option. Please choose 1-5, urls, all, or q")
    
    print("\n🎉 Demo completed! Check the 'scraped_data' folder for saved files.")

def demo_season_standings(scraper: EnhancedNFLScraper, logger: logging.Logger):
    """Demo season standings scraping"""
    print("\n🏆 DEMO: Season Standings (2024)")
    print("URL: https://www.pro-football-reference.com/years/2024/")
    
    afc, nfc = scraper.scrape_season_standings(2024)
    
    print(f"\nAFC Teams ({len(afc)}):")
    for i, team in enumerate(afc[:5], 1):  # Show top 5
        print(f"  {i}. {team.team}: {team.wins}-{team.losses}-{team.ties} ({team.points_for} PF, {team.points_against} PA)")
    
    print(f"\nNFC Teams ({len(nfc)}):")
    for i, team in enumerate(nfc[:5], 1):  # Show top 5
        print(f"  {i}. {team.team}: {team.wins}-{team.losses}-{team.ties} ({team.points_for} PF, {team.points_against} PA)")
    
    print(f"\n📊 Total teams scraped: {len(afc) + len(nfc)}")

def demo_weekly_games(scraper: EnhancedNFLScraper, logger: logging.Logger):
    """Demo weekly games scraping"""
    print("\n🏈 DEMO: Weekly Games (2024 Week 3)")
    print("URL: https://www.pro-football-reference.com/years/2024/week_3.htm")
    
    games = scraper.scrape_weekly_games(2024, 3)
    
    print(f"\nWeek 3 Games ({len(games)}):")
    for i, game in enumerate(games[:10], 1):  # Show first 10
        ot = " (OT)" if game.overtime else ""
        print(f"  {i}. {game.away_team} @ {game.home_team}: {game.away_score}-{game.home_score}{ot}")
    
    if len(games) > 10:
        print(f"  ... and {len(games) - 10} more games")
    
    print(f"\n📊 Total games scraped: {len(games)}")

def demo_team_schedule(scraper: EnhancedNFLScraper, logger: logging.Logger):
    """Demo team schedule scraping"""
    print("\n🏈 DEMO: Team Schedule (Patriots 2024)")
    print("URL: https://www.pro-football-reference.com/teams/nwe/2024.htm")
    
    schedule = scraper.scrape_team_schedule('NWE', 2024)
    
    print(f"\nPatriots 2024 Schedule ({len(schedule)} games):")
    wins = losses = 0
    for i, game in enumerate(schedule[:10], 1):  # Show first 10
        if 'W' in game.result:
            wins += 1
        elif 'L' in game.result:
            losses += 1
        print(f"  Week {game.week}: {game.home_away} vs {game.opponent} - {game.result} ({game.points}-{game.points_allowed})")
    
    if len(schedule) > 10:
        print(f"  ... and {len(schedule) - 10} more games")
    
    print(f"\n📊 Record so far: {wins}-{losses}")

def demo_specific_data_types(scraper: EnhancedNFLScraper, logger: logging.Logger):
    """Demo specific data types scraping"""
    print("\n📊 DEMO: Specific Data Types (Standings + Games for 2023)")
    
    data = scraper.scrape_specific_data_types(['standings', 'games'], [2023])
    
    print(f"\nData scraped:")
    if 'standings' in data:
        afc_teams = len(data['standings']['afc'])
        nfc_teams = len(data['standings']['nfc'])
        print(f"  📋 Standings: {afc_teams} AFC + {nfc_teams} NFC teams")
    
    if 'games' in data:
        total_games = len(data['games'])
        print(f"  🏈 Games: {total_games} total games")
    
    print(f"\n💾 Data saved to scraped_data/ folder")

def demo_comprehensive_scrape(scraper: EnhancedNFLScraper, logger: logging.Logger):
    """Demo mini comprehensive scraping (just 2023-2024)"""
    print("\n🚀 DEMO: Mini Comprehensive Scrape (2023-2024)")
    print("⚠️  This will take several minutes and make many requests!")
    
    confirm = input("Continue? (y/N): ").strip().lower()
    if confirm != 'y':
        print("Skipped comprehensive demo.")
        return
    
    start_time = datetime.now()
    print(f"Started at: {start_time.strftime('%H:%M:%S')}")
    
    # Scrape just 2023-2024 for demo
    data = scraper.scrape_all_seasons_data([2023, 2024])
    
    end_time = datetime.now()
    duration = end_time - start_time
    
    print(f"\n✅ Comprehensive scrape completed!")
    print(f"⏱️  Duration: {duration}")
    print(f"📊 Summary:")
    print(f"   • Seasons: {len(data['metadata']['seasons'])}")
    print(f"   • Total games: {data['metadata']['total_games']}")
    print(f"   • Team records: {data['metadata']['total_team_records']}")
    print(f"   • Sample teams: {list(data['team_schedules'].keys())}")

def show_sample_urls(scraper: EnhancedNFLScraper, logger: logging.Logger):
    """Show sample URLs that get scraped"""
    print("\n🌐 SAMPLE URLs SCRAPED:")
    print("-" * 50)
    
    urls = {
        "2024 Season Standings": "https://www.pro-football-reference.com/years/2024/",
        "2024 Week 3 Games": "https://www.pro-football-reference.com/years/2024/week_3.htm",
        "2023 Week 1 Games": "https://www.pro-football-reference.com/years/2023/week_1.htm", 
        "Patriots 2024": "https://www.pro-football-reference.com/teams/nwe/2024.htm",
        "Cowboys 2023": "https://www.pro-football-reference.com/teams/dal/2023.htm",
        "2024 Wild Card": "https://www.pro-football-reference.com/years/2024/week_19.htm",
        "Super Bowl LVII": "https://www.pro-football-reference.com/years/2023/week_22.htm"
    }
    
    for description, url in urls.items():
        print(f"📄 {description:<20}: {url}")
    
    print("\n🔍 HTML ELEMENTS SCRAPED:")
    print("• Standings: table#afc_standings, table#nfc_standings")
    print("• Games: table#games")
    print("• Team Games: table#games (team-specific page)")

def run_all_demos(scraper: EnhancedNFLScraper, logger: logging.Logger):
    """Run all demos in sequence"""
    print("\n🎯 RUNNING ALL DEMOS...")
    
    demos = [
        ("Season Standings", demo_season_standings),
        ("Weekly Games", demo_weekly_games),
        ("Team Schedule", demo_team_schedule),
        ("Specific Data Types", demo_specific_data_types),
        ("Sample URLs", show_sample_urls)
    ]
    
    for name, demo_func in demos:
        try:
            print(f"\n{'='*60}")
            demo_func(scraper, logger)
            print(f"✅ {name} completed")
        except Exception as e:
            print(f"❌ {name} failed: {str(e)}")
    
    print(f"\n🎉 All demos completed!")

if __name__ == "__main__":
    main()