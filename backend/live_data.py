import os
import requests
import json
from datetime import datetime
from typing import Dict, List, Optional
from backend.config import config

BASE_URL = "https://v3.football.api-sports.io"

class LiveDataManager:
    def __init__(self, league_id: Optional[int] = None, season: Optional[int] = None):
        self.headers = {
            'x-rapidapi-host': "v3.football.api-sports.io",
            'x-rapidapi-key': config.api_football_key
        }
        self.cache_file = "data/live_cache.json"
        self.cache = self.load_cache()
        self.default_league_id = league_id or config.default_league_id
        self.default_season = season or config.default_season
    
    def load_cache(self) -> Dict:
        if os.path.exists(self.cache_file):
            with open(self.cache_file, 'r') as f:
                return json.load(f)
        return {}
    
    def save_cache(self):
        os.makedirs('data', exist_ok=True)
        with open(self.cache_file, 'w') as f:
            json.dump(self.cache, f, indent=2)
    
    def get_live_matches(self) -> List[Dict]:
        if config.api_football_key == 'demo_key':
            return self._get_demo_live_matches()
            
        try:
            url = f"{BASE_URL}/fixtures"
            params = {'live': 'all'}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('response', [])
            elif response.status_code == 401:
                print("⚠️  API-Football key inválida")
                return []
            elif response.status_code == 429:
                print("⚠️  Limite de requisições da API-Football excedido")
                return []
            else:
                print(f"⚠️  API-Football retornou status {response.status_code}")
                return []
        except requests.RequestException as e:
            print(f"⚠️  Erro de rede ao buscar partidas: {e}")
            return []
        except Exception as e:
            print(f"⚠️  Erro inesperado ao buscar partidas: {e}")
            return []
    
    def _get_demo_live_matches(self) -> List[Dict]:
        from datetime import datetime
        return [
            {
                'fixture': {
                    'id': 1001,
                    'status': {'long': 'Match Finished', 'short': 'FT'}
                },
                'teams': {
                    'home': {'name': 'Arsenal'},
                    'away': {'name': 'Chelsea'}
                },
                'goals': {'home': 2, 'away': 1},
                'league': {'name': 'Demo Premier League'}
            },
            {
                'fixture': {
                    'id': 1002,
                    'status': {'long': 'Second Half', 'short': '2H'}
                },
                'teams': {
                    'home': {'name': 'Liverpool'},
                    'away': {'name': 'Manchester United'}
                },
                'goals': {'home': 1, 'away': 1},
                'league': {'name': 'Demo Premier League'}
            }
        ]
    
    def get_team_statistics(self, team_id: int, season: Optional[int] = None, 
                           league_id: Optional[int] = None) -> Optional[Dict]:
        if config.api_football_key == 'demo_key':
            return self._get_demo_stats(team_id)
            
        try:
            url = f"{BASE_URL}/teams/statistics"
            params = {
                'team': team_id, 
                'season': season or self.default_season, 
                'league': league_id or self.default_league_id
            }
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('response', {})
            elif response.status_code >= 400:
                print(f"API-Football erro {response.status_code} ao buscar estatísticas")
            return None
        except Exception as e:
            print(f"Erro ao buscar estatísticas: {e}")
            return None
    
    def _get_demo_stats(self, team_id: int) -> Dict:
        import random
        random.seed(team_id)
        
        total_matches = random.randint(25, 38)
        
        wins = random.randint(int(total_matches * 0.2), int(total_matches * 0.45))
        remaining_after_wins = total_matches - wins
        draws = random.randint(0, min(12, remaining_after_wins))
        losses = total_matches - wins - draws
        
        min_goals_for = wins + 10
        max_goals_for = wins * 2 + draws + 15
        goals_for = random.randint(min_goals_for, max(min_goals_for, max_goals_for))
        
        min_goals_against = losses + 10
        max_goals_against = total_matches * 2
        goals_against = random.randint(min_goals_against, max(min_goals_against, max_goals_against))
        
        return {
            'league': {'name': 'Demo League', 'season': 2024},
            'fixtures': {
                'played': {'total': total_matches},
                'wins': {'total': wins, 'home': wins // 2, 'away': wins - wins // 2},
                'draws': {'total': draws, 'home': draws // 2, 'away': draws - draws // 2},
                'loses': {'total': losses, 'home': losses // 2, 'away': losses - losses // 2}
            },
            'goals': {
                'for': {
                    'total': {'total': goals_for},
                    'average': {'total': goals_for / total_matches if total_matches > 0 else 1.5}
                },
                'against': {
                    'total': {'total': goals_against},
                    'average': {'total': goals_against / total_matches if total_matches > 0 else 1.2}
                }
            }
        }
    
    def get_h2h_matches(self, team1_id: int, team2_id: int) -> List[Dict]:
        if config.api_football_key == 'demo_key':
            return self._get_demo_h2h(team1_id, team2_id)
            
        try:
            url = f"{BASE_URL}/fixtures/headtohead"
            params = {'h2h': f"{team1_id}-{team2_id}", 'last': 10}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('response', [])
            return []
        except Exception as e:
            print(f"Erro ao buscar confrontos diretos: {e}")
            return []
    
    def _get_demo_h2h(self, team1_id: int, team2_id: int) -> List[Dict]:
        import random
        random.seed(team1_id + team2_id)
        
        matches = []
        for i in range(random.randint(3, 8)):
            home_winner = random.choice([True, False, None])
            matches.append({
                'teams': {
                    'home': {
                        'id': team1_id if i % 2 == 0 else team2_id,
                        'winner': home_winner
                    },
                    'away': {
                        'id': team2_id if i % 2 == 0 else team1_id,
                        'winner': not home_winner if home_winner is not None else None
                    }
                },
                'fixture': {'status': {'short': 'FT'}}
            })
        
        return matches
    
    def search_team(self, team_name: str) -> Optional[Dict]:
        if config.api_football_key == 'demo_key':
            return self._get_demo_team(team_name)
            
        try:
            url = f"{BASE_URL}/teams"
            params = {'search': team_name}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                teams = data.get('response', [])
                if teams and 'team' in teams[0]:
                    return teams[0]['team']
            elif response.status_code >= 400:
                print(f"API-Football erro {response.status_code} ao buscar time")
            return None
        except Exception as e:
            print(f"Erro ao buscar time: {e}")
            return None
    
    def _get_demo_team(self, team_name: str) -> Dict:
        demo_teams = {
            'arsenal': {'id': 42, 'name': 'Arsenal', 'country': 'England', 'logo': ''},
            'chelsea': {'id': 49, 'name': 'Chelsea', 'country': 'England', 'logo': ''},
            'manchester united': {'id': 33, 'name': 'Manchester United', 'country': 'England', 'logo': ''},
            'liverpool': {'id': 40, 'name': 'Liverpool', 'country': 'England', 'logo': ''},
            'barcelona': {'id': 529, 'name': 'Barcelona', 'country': 'Spain', 'logo': ''},
            'real madrid': {'id': 541, 'name': 'Real Madrid', 'country': 'Spain', 'logo': ''},
            'manchester city': {'id': 50, 'name': 'Manchester City', 'country': 'England', 'logo': ''},
            'tottenham': {'id': 47, 'name': 'Tottenham', 'country': 'England', 'logo': ''},
            'bayern munich': {'id': 157, 'name': 'Bayern Munich', 'country': 'Germany', 'logo': ''},
            'psg': {'id': 85, 'name': 'PSG', 'country': 'France', 'logo': ''},
            'juventus': {'id': 496, 'name': 'Juventus', 'country': 'Italy', 'logo': ''},
            'ac milan': {'id': 489, 'name': 'AC Milan', 'country': 'Italy', 'logo': ''},
        }
        
        team_key = team_name.lower().strip()
        if team_key in demo_teams:
            return demo_teams[team_key]
        
        team_id = abs(hash(team_name)) % 9000 + 1000
        return {
            'id': team_id,
            'name': team_name.title(),
            'country': 'Demo',
            'logo': ''
        }
    
    def get_fixtures_by_date(self, date: str) -> List[Dict]:
        if config.api_football_key == 'demo_key':
            return self._get_demo_fixtures_by_date(date)
            
        try:
            url = f"{BASE_URL}/fixtures"
            params = {'date': date}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('response', [])
            elif response.status_code >= 400:
                print(f"⚠️  API-Football erro {response.status_code} ao buscar jogos")
            return []
        except Exception as e:
            print(f"⚠️  Erro ao buscar jogos por data: {e}")
            return []
    
    def _get_demo_fixtures_by_date(self, date: str) -> List[Dict]:
        return [
            {
                'fixture': {
                    'id': 2001,
                    'date': f'{date}T15:00:00+00:00'
                },
                'teams': {
                    'home': {'name': 'Barcelona'},
                    'away': {'name': 'Real Madrid'}
                },
                'league': {
                    'name': 'Demo La Liga',
                    'country': 'Spain'
                }
            },
            {
                'fixture': {
                    'id': 2002,
                    'date': f'{date}T17:30:00+00:00'
                },
                'teams': {
                    'home': {'name': 'Arsenal'},
                    'away': {'name': 'Liverpool'}
                },
                'league': {
                    'name': 'Demo Premier League',
                    'country': 'England'
                }
            }
        ]
    
    def get_team_form(self, team_id: int, last_n: int = 5) -> str:
        if config.api_football_key == 'demo_key':
            import random
            random.seed(team_id)
            return ''.join(random.choices(['W', 'D', 'L'], weights=[0.45, 0.25, 0.30], k=last_n))
            
        try:
            url = f"{BASE_URL}/fixtures"
            params = {'team': team_id, 'last': last_n}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                fixtures = data.get('response', [])
                
                form = []
                for fixture in fixtures:
                    if fixture['fixture']['status']['short'] == 'FT':
                        home_team = fixture['teams']['home']['id']
                        winner = fixture['teams']['home']['winner']
                        
                        if home_team == team_id:
                            if winner:
                                form.append('W')
                            elif winner is None:
                                form.append('D')
                            else:
                                form.append('L')
                        else:
                            winner_away = fixture['teams']['away']['winner']
                            if winner_away:
                                form.append('W')
                            elif winner_away is None:
                                form.append('D')
                            else:
                                form.append('L')
                
                return ''.join(form[::-1])
            return "N/A"
        except Exception as e:
            print(f"Erro ao buscar forma do time: {e}")
            return "N/A"

def update_live_data():
    print("🔄 Atualizando dados das ligas em tempo real...")
    
    try:
        manager = LiveDataManager()
        
        live_matches = manager.get_live_matches()
        print(f"✅ {len(live_matches)} partidas encontradas")
        
        manager.cache['last_update'] = datetime.now().isoformat()
        manager.cache['live_matches'] = live_matches
        manager.save_cache()
        
        return len(live_matches)
    except Exception as e:
        print(f"⚠️  Erro ao atualizar dados: {e}")
        print("ℹ️  Sistema continuará com dados em cache/demo")
        return 0
