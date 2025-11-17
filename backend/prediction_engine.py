import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Tuple, Optional
from datetime import datetime
from backend.live_data import LiveDataManager

class PredictMatch:
    def __init__(self):
        self.live_data = LiveDataManager()
        self.model = self.load_or_create_model()
        
    def load_or_create_model(self):
        model_path = "models/model.pkl"
        
        if os.path.exists(model_path):
            try:
                return joblib.load(model_path)
            except Exception as e:
                print(f"Erro ao carregar modelo: {e}")
        
        from sklearn.ensemble import RandomForestClassifier
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        
        X_dummy = np.random.rand(100, 10)
        y_dummy = np.random.randint(0, 3, 100)
        model.fit(X_dummy, y_dummy)
        
        os.makedirs('models', exist_ok=True)
        joblib.dump(model, model_path)
        
        return model
    
    def parse_match_query(self, query: str) -> Tuple[Optional[str], Optional[str]]:
        query = query.lower().strip()
        
        separators = [' vs ', ' x ', ' versus ', ' v ']
        
        for sep in separators:
            if sep in query:
                teams = query.split(sep)
                if len(teams) == 2:
                    return teams[0].strip().title(), teams[1].strip().title()
        
        return None, None
    
    def extract_features(self, team1_stats: Optional[Dict], team2_stats: Optional[Dict], 
                        h2h_data: list, form1: str, form2: str) -> np.ndarray:
        features = []
        
        if team1_stats and 'fixtures' in team1_stats:
            team1_wins = team1_stats['fixtures']['wins']['total'] or 0
            team1_draws = team1_stats['fixtures']['draws']['total'] or 0
            team1_losses = team1_stats['fixtures']['loses']['total'] or 0
            team1_total = team1_wins + team1_draws + team1_losses or 1
            
            features.extend([
                team1_wins / team1_total,
                team1_draws / team1_total,
                team1_losses / team1_total
            ])
        else:
            features.extend([0.5, 0.25, 0.25])
        
        if team2_stats and 'fixtures' in team2_stats:
            team2_wins = team2_stats['fixtures']['wins']['total'] or 0
            team2_draws = team2_stats['fixtures']['draws']['total'] or 0
            team2_losses = team2_stats['fixtures']['loses']['total'] or 0
            team2_total = team2_wins + team2_draws + team2_losses or 1
            
            features.extend([
                team2_wins / team2_total,
                team2_draws / team2_total,
                team2_losses / team2_total
            ])
        else:
            features.extend([0.5, 0.25, 0.25])
        
        form1_score = form1.count('W') * 3 + form1.count('D') if form1 != "N/A" else 7.5
        form2_score = form2.count('W') * 3 + form2.count('D') if form2 != "N/A" else 7.5
        features.extend([form1_score / 15, form2_score / 15])
        
        h2h_team1_wins = sum(1 for match in h2h_data if self._is_team1_winner(match))
        h2h_total = len(h2h_data) if h2h_data else 1
        features.append(h2h_team1_wins / h2h_total)
        
        features.append(0.5)
        
        return np.array(features).reshape(1, -1)
    
    def _is_team1_winner(self, match: Dict) -> bool:
        try:
            home_winner = match['teams']['home']['winner']
            return home_winner if home_winner is not None else False
        except:
            return False
    
    def predict_outcome(self, features: np.ndarray) -> Tuple[int, np.ndarray]:
        try:
            prediction = self.model.predict(features)[0]
            probabilities = self.model.predict_proba(features)[0]
            return prediction, probabilities
        except:
            return 1, np.array([0.33, 0.34, 0.33])
    
    def estimate_score(self, team1_stats: Optional[Dict], team2_stats: Optional[Dict]) -> str:
        team1_avg = 1.5
        team2_avg = 1.5
        
        if team1_stats and 'goals' in team1_stats:
            team1_avg = team1_stats['goals']['for']['average']['total'] or 1.5
        
        if team2_stats and 'goals' in team2_stats:
            team2_avg = team2_stats['goals']['for']['average']['total'] or 1.5
        
        score1 = round(team1_avg)
        score2 = round(team2_avg)
        
        return f"{score1}-{score2}"
    
    def get_prediction(self, query: str) -> Dict:
        team1_name, team2_name = self.parse_match_query(query)
        
        if not team1_name or not team2_name:
            return {
                "error": "Formato inválido. Use: 'Time1 vs Time2'",
                "example": "Manchester United vs Liverpool"
            }
        
        team1 = self.live_data.search_team(team1_name)
        team2 = self.live_data.search_team(team2_name)
        
        if not team1 or not team2:
            return {
                "error": f"Times não encontrados: {team1_name if not team1 else team2_name}",
                "searched": {"team1": team1_name, "team2": team2_name}
            }
        
        team1_id = team1['id']
        team2_id = team2['id']
        
        team1_stats = self.live_data.get_team_statistics(team1_id)
        team2_stats = self.live_data.get_team_statistics(team2_id)
        h2h_data = self.live_data.get_h2h_matches(team1_id, team2_id)
        form1 = self.live_data.get_team_form(team1_id)
        form2 = self.live_data.get_team_form(team2_id)
        
        features = self.extract_features(team1_stats, team2_stats, h2h_data, form1, form2)
        
        prediction, probabilities = self.predict_outcome(features)
        estimated_score = self.estimate_score(team1_stats, team2_stats)
        
        outcome_map = {
            0: f"Vitória {team1['name']}",
            1: "Empate",
            2: f"Vitória {team2['name']}"
        }
        
        return {
            "match": f"{team1['name']} vs {team2['name']}",
            "prediction": outcome_map[prediction],
            "probabilities": {
                f"Vitória {team1['name']}": f"{probabilities[0]*100:.1f}%",
                "Empate": f"{probabilities[1]*100:.1f}%",
                f"Vitória {team2['name']}": f"{probabilities[2]*100:.1f}%"
            },
            "estimated_score": estimated_score,
            "team_forms": {
                team1['name']: form1,
                team2['name']: form2
            },
            "h2h_matches": len(h2h_data),
            "analysis_date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
