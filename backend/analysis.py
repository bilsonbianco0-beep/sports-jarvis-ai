import requests
from typing import Dict, List, Optional
from backend.live_data import LiveDataManager

class PlayerTeamAnalysis:
    def __init__(self):
        self.live_data = LiveDataManager()
    
    def analyze_team_performance(self, team_name: str) -> Dict:
        team = self.live_data.search_team(team_name)
        
        if not team:
            return {"error": f"Time não encontrado: {team_name}"}
        
        team_id = team['id']
        stats = self.live_data.get_team_statistics(team_id)
        form = self.live_data.get_team_form(team_id)
        
        if not stats:
            return {
                "team": team['name'],
                "status": "Dados não disponíveis"
            }
        
        fixtures = stats.get('fixtures', {})
        goals = stats.get('goals', {})
        
        total_played = fixtures.get('played', {}).get('total', 0)
        total_wins = fixtures.get('wins', {}).get('total', 0)
        total_draws = fixtures.get('draws', {}).get('total', 0)
        total_losses = fixtures.get('loses', {}).get('total', 0)
        
        win_rate = (total_wins / total_played * 100) if total_played > 0 else 0
        
        goals_for = goals.get('for', {}).get('total', {}).get('total', 0)
        goals_against = goals.get('against', {}).get('total', {}).get('total', 0)
        
        return {
            "team": team['name'],
            "league": stats.get('league', {}).get('name', 'N/A'),
            "season": stats.get('league', {}).get('season', 'N/A'),
            "matches_played": total_played,
            "record": {
                "wins": total_wins,
                "draws": total_draws,
                "losses": total_losses
            },
            "win_rate": f"{win_rate:.1f}%",
            "goals": {
                "scored": goals_for,
                "conceded": goals_against,
                "difference": goals_for - goals_against,
                "avg_scored": f"{(goals_for / total_played):.2f}" if total_played > 0 else "0.00",
                "avg_conceded": f"{(goals_against / total_played):.2f}" if total_played > 0 else "0.00"
            },
            "current_form": form,
            "home_performance": {
                "wins": fixtures.get('wins', {}).get('home', 0),
                "draws": fixtures.get('draws', {}).get('home', 0),
                "losses": fixtures.get('loses', {}).get('home', 0)
            },
            "away_performance": {
                "wins": fixtures.get('wins', {}).get('away', 0),
                "draws": fixtures.get('draws', {}).get('away', 0),
                "losses": fixtures.get('loses', {}).get('away', 0)
            }
        }
    
    def compare_teams(self, team1_name: str, team2_name: str) -> Dict:
        team1_analysis = self.analyze_team_performance(team1_name)
        team2_analysis = self.analyze_team_performance(team2_name)
        
        if "error" in team1_analysis or "error" in team2_analysis:
            return {
                "error": "Um ou ambos os times não foram encontrados",
                "team1": team1_analysis,
                "team2": team2_analysis
            }
        
        team1 = self.live_data.search_team(team1_name)
        team2 = self.live_data.search_team(team2_name)
        
        if not team1 or not team2:
            return {
                "error": "Times não encontrados para comparação H2H"
            }
        
        h2h_matches = self.live_data.get_h2h_matches(team1['id'], team2['id'])
        
        team1_h2h_wins = 0
        team2_h2h_wins = 0
        draws = 0
        
        for match in h2h_matches:
            home_winner = match['teams']['home']['winner']
            home_id = match['teams']['home']['id']
            
            if home_winner is None:
                draws += 1
            elif (home_winner and home_id == team1['id']) or (not home_winner and home_id == team2['id']):
                team1_h2h_wins += 1
            else:
                team2_h2h_wins += 1
        
        return {
            "comparison": f"{team1['name']} vs {team2['name']}",
            "team1": team1_analysis,
            "team2": team2_analysis,
            "head_to_head": {
                "total_matches": len(h2h_matches),
                f"{team1['name']} wins": team1_h2h_wins,
                f"{team2['name']} wins": team2_h2h_wins,
                "draws": draws
            },
            "advantage": self._determine_advantage(team1_analysis, team2_analysis)
        }
    
    def _determine_advantage(self, team1_stats: Dict, team2_stats: Dict) -> str:
        if "error" in team1_stats or "error" in team2_stats:
            return "Dados insuficientes"
        
        team1_wins = team1_stats['record']['wins']
        team2_wins = team2_stats['record']['wins']
        team1_played = team1_stats['matches_played']
        team2_played = team2_stats['matches_played']
        
        team1_win_rate = (team1_wins / team1_played) if team1_played > 0 else 0
        team2_win_rate = (team2_wins / team2_played) if team2_played > 0 else 0
        
        if team1_win_rate > team2_win_rate + 0.1:
            return f"{team1_stats['team']} tem vantagem clara"
        elif team2_win_rate > team1_win_rate + 0.1:
            return f"{team2_stats['team']} tem vantagem clara"
        else:
            return "Times equilibrados"
    
    def get_top_leagues_today(self) -> List[Dict]:
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        
        fixtures = self.live_data.get_fixtures_by_date(today)
        
        leagues = {}
        for fixture in fixtures[:20]:
            league_name = fixture['league']['name']
            if league_name not in leagues:
                leagues[league_name] = {
                    "league": league_name,
                    "country": fixture['league']['country'],
                    "matches": []
                }
            
            leagues[league_name]['matches'].append({
                "home": fixture['teams']['home']['name'],
                "away": fixture['teams']['away']['name'],
                "time": fixture['fixture']['date']
            })
        
        return list(leagues.values())[:10]
