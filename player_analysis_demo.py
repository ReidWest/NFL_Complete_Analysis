#!/usr/bin/env python3
"""
Complete Player Analysis Demo Script
Demonstrates all player data scraping and analysis capabilities
"""

import sys
import os
import logging
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrapers.player_advanced_scraper import PlayerAdvancedScraper
from utils.logger import setup_logger

def main():
    """Demonstrate all player analysis capabilities"""
    
    # Setup logging
    logger = setup_logger(__name__)
    logger.info("Starting Player Analysis Demo")
    
    # Initialize player scraper
    scraper = PlayerAdvancedScraper()
    
    print("🏈 NFL Player Analysis Demo - Advanced Matchup Analytics")
    print("=" * 70)
    
    print("\n🎯 ANALYSIS CAPABILITIES:")
    print("1. QB Performance vs Pass Defense Quality")
    print("2. RB Performance vs Run Defense Quality") 
    print("3. Weather Impact Analysis (planned)")
    print("4. Individual Player Game Logs")
    print("5. Advanced Statistics Integration")
    print("6. Comprehensive Multi-Position Analysis")
    
    print(f"\n📊 KEY RESEARCH QUESTIONS:")
    print("• Do elite QBs perform disproportionately better vs bad pass defenses?")
    print("• Which RBs have the biggest performance gap vs good/bad run defenses?")
    print("• How does weather impact different player types?")
    print("• Which players are most 'matchup dependent'?")
    
    # Demo options
    demo_options = {
        "1": demo_qb_vs_defense,
        "2": demo_rb_vs_defense,
        "3": demo_player_game_logs,
        "4": demo_defensive_rankings,
        "5": demo_comprehensive_analysis,
        "examples": show_analysis_examples,
        "api": show_api_endpoints,
        "all": run_all_player_demos
    }
    
    print(f"\n🚀 DEMO OPTIONS:")
    print("1. QB vs Pass Defense Analysis")
    print("2. RB vs Run Defense Analysis")
    print("3. Individual Player Game Logs")
    print("4. Defensive Rankings Data")
    print("5. Comprehensive Multi-Position Analysis")
    print("examples. Show Analysis Examples")
    print("api. Show API Endpoints")
    print("all. Run All Demos")
    print("q. Quit")
    
    while True:
        choice = input("\n💡 Choose a demo option (1-5, examples, api, all, q): ").strip().lower()
        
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
            print("❌ Invalid option. Please choose 1-5, examples, api, all, or q")
    
    print("\n🎉 Player Analysis Demo completed!")
    print("📁 Check 'player_data' and 'analysis_results' folders for saved files")
    print("🌐 Start the API server with 'python main.py' to use web endpoints")

def demo_qb_vs_defense(scraper: PlayerAdvancedScraper, logger: logging.Logger):
    """Demo QB vs defense analysis"""
    print("\n🏈 DEMO: QB Performance vs Pass Defense Quality")
    print("Research Question: Do certain QBs perform disproportionately better vs bad pass defenses?")
    print("-" * 70)
    
    qbs = ['Josh Allen', 'Patrick Mahomes']
    seasons = [2023, 2024]
    
    print(f"Analyzing QBs: {qbs}")
    print(f"Seasons: {seasons}")
    print("⚠️  This may take several minutes due to scraping multiple player pages...")
    
    confirm = input("Continue with QB analysis? (y/N): ").strip().lower()
    if confirm != 'y':
        print("Skipped QB analysis demo.")
        return
    
    start_time = datetime.now()
    results = scraper.analyze_qb_vs_defense(qbs, seasons)
    duration = datetime.now() - start_time
    
    print(f"\n📊 RESULTS (completed in {duration}):")
    for qb, data in results.items():
        print(f"\n🏈 {qb}:")
        
        vs_top_10 = data.get('vs_top_10_defense', {})
        vs_bottom_10 = data.get('vs_bottom_10_defense', {})
        
        if vs_top_10 and vs_bottom_10:
            top_yards = vs_top_10.get('passing_yards', 0)
            bottom_yards = vs_bottom_10.get('passing_yards', 0)
            differential = bottom_yards - top_yards
            
            print(f"  📈 vs Top 10 Defense: {top_yards} yards/game ({vs_top_10.get('games', 0)} games)")
            print(f"  📈 vs Bottom 10 Defense: {bottom_yards} yards/game ({vs_bottom_10.get('games', 0)} games)")
            print(f"  🔥 Differential: +{differential:.1f} yards vs bad defenses")
            
            if top_yards > 0:
                exploitation = (differential / top_yards) * 100
                print(f"  💡 Exploitation Factor: {exploitation:.1f}% better vs bad defenses")
        
        print(f"  📊 Total Games: {data.get('total_games', 0)}")

def demo_rb_vs_defense(scraper: PlayerAdvancedScraper, logger: logging.Logger):
    """Demo RB vs defense analysis"""
    print("\n🏃 DEMO: RB Performance vs Run Defense Quality")
    print("Research Question: Which RBs have the biggest performance gap vs good/bad run defenses?")
    print("-" * 70)
    
    rbs = ['Derrick Henry', 'Josh Jacobs']
    seasons = [2023]
    
    print(f"Analyzing RBs: {rbs}")
    print(f"Seasons: {seasons}")
    
    confirm = input("Continue with RB analysis? (y/N): ").strip().lower()
    if confirm != 'y':
        print("Skipped RB analysis demo.")
        return
    
    start_time = datetime.now()
    results = scraper.analyze_rb_vs_defense(rbs, seasons)
    duration = datetime.now() - start_time
    
    print(f"\n📊 RESULTS (completed in {duration}):")
    for rb, data in results.items():
        print(f"\n🏃 {rb}:")
        
        vs_good = data.get('vs_good_run_defense', {})
        vs_bad = data.get('vs_bad_run_defense', {})
        differential = data.get('performance_differential', {})
        
        if vs_good and vs_bad:
            print(f"  📈 vs Good Run Defense: {vs_good.get('rush_yards', 0)} yards/game, {vs_good.get('yards_per_carry', 0)} YPC")
            print(f"  📈 vs Bad Run Defense: {vs_bad.get('rush_yards', 0)} yards/game, {vs_bad.get('yards_per_carry', 0)} YPC")
            
            if differential:
                print(f"  🔥 Differentials:")
                print(f"     • Yards: +{differential.get('yards_differential', 0)} vs bad run D")
                print(f"     • YPC: +{differential.get('ypc_differential', 0)} vs bad run D") 
                print(f"     • TDs: +{differential.get('td_differential', 0)} vs bad run D")

def demo_player_game_logs(scraper: PlayerAdvancedScraper, logger: logging.Logger):
    """Demo individual player game logs"""
    print("\n📋 DEMO: Individual Player Game Logs")
    print("Shows detailed game-by-game performance with opponent context")
    print("-" * 70)
    
    player = "Josh Allen"
    seasons = [2024]
    
    print(f"Fetching game logs for: {player}")
    print(f"Seasons: {seasons}")
    
    game_logs = scraper.scrape_player_game_logs(player, seasons)
    
    if not game_logs:
        print(f"❌ No game logs found for {player}")
        return
    
    print(f"\n📊 {player} Game Logs ({len(game_logs)} games):")
    print(f"{'Week':<4} {'Opponent':<12} {'Result':<6} {'Pass Yds':<8} {'TDs':<4} {'Defense Rank':<12}")
    print("-" * 60)
    
    for game in game_logs[:10]:  # Show first 10 games
        basic_stats = game.basic_stats or {}
        defense_rank = game.opponent_defense_ranking.get('overall_rank', 'N/A') if game.opponent_defense_ranking else 'N/A'
        
        print(f"{game.week:<4} {game.opponent:<12} {game.result:<6} "
              f"{basic_stats.get('passing_yards', 0):<8} "
              f"{basic_stats.get('passing_tds', 0):<4} #{defense_rank}")
    
    if len(game_logs) > 10:
        print(f"... and {len(game_logs) - 10} more games")

def demo_defensive_rankings(scraper: PlayerAdvancedScraper, logger: logging.Logger):
    """Demo defensive rankings data"""
    print("\n🛡️ DEMO: Defensive Rankings Data")
    print("Shows how teams are ranked defensively for matchup analysis")
    print("-" * 70)
    
    year = 2024
    print(f"Fetching defensive rankings for {year}...")
    
    rankings = scraper.get_defensive_rankings(year)
    
    if not rankings:
        print(f"❌ No defensive rankings found for {year}")
        return
    
    # Sort by overall rank
    sorted_teams = sorted(rankings.items(), key=lambda x: x[1].get('overall_rank', 99))
    
    print(f"\n📊 {year} Defensive Rankings:")
    print(f"{'Rank':<4} {'Team':<12} {'Pass Yds/G':<10} {'Rush Yds/G':<10} {'Pts/G':<8}")
    print("-" * 50)
    
    for i, (team, data) in enumerate(sorted_teams[:10], 1):
        print(f"{i:<4} {team:<12} {data.get('pass_yards_allowed', 0):<10} "
              f"{data.get('rush_yards_allowed', 0):<10} {data.get('points_allowed', 0):<8}")
    
    print("\nTop 10 = Elite Defenses | Bottom 10 = Poor Defenses")
    print("This data is used to categorize matchup difficulty")

def demo_comprehensive_analysis(scraper: PlayerAdvancedScraper, logger: logging.Logger):
    """Demo comprehensive multi-position analysis"""
    print("\n🎯 DEMO: Comprehensive Multi-Position Analysis")
    print("Analyzes multiple positions and analysis types simultaneously")
    print("-" * 70)
    
    positions = ['QB', 'RB']
    seasons = [2023]
    analysis_types = ['vs_defense_quality']
    
    print(f"Positions: {positions}")
    print(f"Seasons: {seasons}")
    print(f"Analysis Types: {analysis_types}")
    print("⚠️  This is a comprehensive analysis that may take 15-30 minutes!")
    
    confirm = input("Continue with comprehensive analysis? (y/N): ").strip().lower()
    if confirm != 'y':
        print("Skipped comprehensive analysis demo.")
        return
    
    start_time = datetime.now()
    results = scraper.scrape_for_matchup_analysis(positions, seasons, analysis_types)
    duration = datetime.now() - start_time
    
    print(f"\n📊 COMPREHENSIVE ANALYSIS RESULTS:")
    print(f"⏱️  Duration: {duration}")
    print(f"📁 Results saved to: player_data/ and analysis_results/")
    
    metadata = results.get('metadata', {})
    print(f"🎯 Analysis completed for {len(metadata.get('positions', []))} positions")
    
    players_analyzed = results.get('players', {})
    for position, players in players_analyzed.items():
        print(f"📊 {position}: {len(players)} players analyzed")

def show_analysis_examples(scraper: PlayerAdvancedScraper, logger: logging.Logger):
    """Show example analysis results and interpretations"""
    print("\n📈 EXAMPLE ANALYSIS RESULTS & INTERPRETATIONS")
    print("=" * 70)
    
    print("\n🏈 QB vs Defense Example:")
    print("Player: Josh Allen")
    print("• vs Top 10 Pass Defense: 245 yards/game (8 games)")
    print("• vs Bottom 10 Pass Defense: 310 yards/game (6 games)")
    print("• Differential: +65 yards vs bad defenses")
    print("• Exploitation Factor: 26.5% better vs bad defenses")
    print("💡 Interpretation: High matchup dependency - much better vs weak defenses")
    
    print("\n🏃 RB vs Defense Example:")
    print("Player: Derrick Henry") 
    print("• vs Good Run Defense (≤100 yds/game): 85 yards/game, 4.2 YPC")
    print("• vs Bad Run Defense (≥140 yds/game): 145 yards/game, 5.8 YPC")
    print("• Differentials: +60 yards, +1.6 YPC, +0.8 TDs vs bad run defenses")
    print("💡 Interpretation: Massive matchup dependency - elite vs weak run defenses")
    
    print("\n🌡️ Weather Impact Example (Planned):")
    print("Player: Tom Brady (Historical)")
    print("• Dome Games: 285 yards/game, 65% completion")
    print("• Wind 15+ mph: 220 yards/game, 58% completion") 
    print("• Rain Games: 195 yards/game, 55% completion")
    print("💡 Interpretation: Significant weather sensitivity")
    
    print("\n🔍 ANALYSIS METHODOLOGY:")
    print("✅ Defense Quality Classification:")
    print("   • Top 10: Teams ranked 1-10 in yards allowed")
    print("   • Bottom 10: Teams ranked 23-32 in yards allowed")
    print("✅ Sample Size: Minimum 4 games for reliable analysis")
    print("✅ Statistical Significance: Large samples provide better insights")

def show_api_endpoints(scraper: PlayerAdvancedScraper, logger: logging.Logger):
    """Show available API endpoints for player analysis"""
    print("\n🌐 PLAYER ANALYSIS API ENDPOINTS")
    print("=" * 70)
    
    print("\n📋 Individual Player Data:")
    print("GET /api/v3/players/{player_name}/game-logs?seasons=2023,2024")
    print("   • Get comprehensive game logs for specific player")
    print("   • Includes opponent defense rankings and basic stats")
    
    print("\n🏈 QB Analysis:")
    print("GET /api/v3/analysis/qb-vs-defense?quarterbacks=Josh Allen,Patrick Mahomes&seasons=2022,2023,2024")
    print("   • Analyzes QB performance vs good and bad pass defenses")
    print("   • Returns differential rankings and exploitation factors")
    
    print("\n🏃 RB Analysis:")
    print("GET /api/v3/analysis/rb-vs-defense?running_backs=Derrick Henry,Josh Jacobs&seasons=2022,2023,2024")
    print("   • Analyzes RB performance vs good and bad run defenses")
    print("   • Returns yards and YPC differentials")
    
    print("\n🎯 Comprehensive Analysis:")
    print("GET /api/v3/analysis/comprehensive?positions=QB,RB&seasons=2023,2024&analysis_types=vs_defense_quality")
    print("   • Background task for multi-position analysis")
    print("   • Analyzes top players across positions")
    
    print("\n📊 Top Performers:")
    print("GET /api/v3/players/top-performers?position=QB&seasons=2023,2024&metric=yards")
    print("   • Get top performing players by position and metric")
    
    print("\n📖 Methodology:")
    print("GET /api/v3/analysis/methodology")
    print("   • Detailed information about analysis methods and data sources")
    
    print("\n🚀 TO USE THE API:")
    print("1. Start server: python main.py")
    print("2. Visit: http://localhost:8000/docs")
    print("3. Try endpoints with interactive documentation")

def run_all_player_demos(scraper: PlayerAdvancedScraper, logger: logging.Logger):
    """Run all player demos in sequence"""
    print("\n🎯 RUNNING ALL PLAYER DEMOS...")
    
    demos = [
        ("Player Game Logs", demo_player_game_logs),
        ("Defensive Rankings", demo_defensive_rankings),
        ("Analysis Examples", show_analysis_examples),
        ("API Endpoints", show_api_endpoints)
    ]
    
    for name, demo_func in demos:
        try:
            print(f"\n{'='*70}")
            demo_func(scraper, logger)
            print(f"✅ {name} completed")
        except Exception as e:
            print(f"❌ {name} failed: {str(e)}")
    
    print(f"\n🎉 All player demos completed!")
    print("⚠️  Skipped time-intensive analyses (QB/RB vs Defense, Comprehensive)")
    print("   Run those individually if desired")

if __name__ == "__main__":
    main()