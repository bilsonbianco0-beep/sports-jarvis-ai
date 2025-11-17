import os
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
from typing import List, Dict
from sklearn.ensemble import RandomForestClassifier

class LearningEngine:
    def __init__(self):
        self.model_path = "models/model.pkl"
        self.training_data_path = "data/training_data.csv"
        self.model = self.load_model()
    
    def load_model(self):
        if os.path.exists(self.model_path):
            return joblib.load(self.model_path)
        
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        return model
    
    def save_model(self):
        os.makedirs('models', exist_ok=True)
        joblib.dump(self.model, self.model_path)
        print(f"✅ Modelo salvo em {self.model_path}")
    
    def collect_match_result(self, features: np.ndarray, actual_result: int):
        os.makedirs('data', exist_ok=True)
        
        if os.path.exists(self.training_data_path):
            df = pd.read_csv(self.training_data_path)
        else:
            df = pd.DataFrame()
        
        new_row = {}
        for i in range(features.shape[1]):
            new_row[f'feature_{i}'] = features[0, i]
        new_row['result'] = actual_result
        new_row['timestamp'] = datetime.now().isoformat()
        
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df.to_csv(self.training_data_path, index=False)
        
        print(f"📝 Resultado coletado: {actual_result}")
    
    def update_model(self) -> Dict:
        if not os.path.exists(self.training_data_path):
            return {
                "status": "error",
                "message": "Nenhum dado de treinamento disponível"
            }
        
        df = pd.read_csv(self.training_data_path)
        
        if len(df) < 10:
            return {
                "status": "warning",
                "message": f"Dados insuficientes para retreinamento. Atual: {len(df)}, Mínimo: 10"
            }
        
        feature_columns = [col for col in df.columns if col.startswith('feature_')]
        X = df[feature_columns].values
        y = df['result'].values
        
        try:
            self.model.fit(X, y)
            
            self.save_model()
            
            score = self.model.score(X, y)
            
            return {
                "status": "success",
                "message": "Modelo atualizado com sucesso",
                "training_samples": len(df),
                "accuracy": f"{score*100:.2f}%",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Erro ao atualizar modelo: {str(e)}"
            }
    
    def get_model_performance(self) -> Dict:
        if not os.path.exists(self.training_data_path):
            return {
                "status": "no_data",
                "message": "Nenhum histórico de previsões"
            }
        
        df = pd.read_csv(self.training_data_path)
        
        total_predictions = len(df)
        
        outcome_counts = df['result'].value_counts().to_dict()
        
        return {
            "status": "success",
            "total_predictions": total_predictions,
            "outcome_distribution": {
                "home_wins": outcome_counts.get(0, 0),
                "draws": outcome_counts.get(1, 0),
                "away_wins": outcome_counts.get(2, 0)
            },
            "model_type": "RandomForestClassifier",
            "last_update": datetime.now().isoformat()
        }

def update_model():
    engine = LearningEngine()
    result = engine.update_model()
    print(f"🤖 {result['message']}")
    return result
