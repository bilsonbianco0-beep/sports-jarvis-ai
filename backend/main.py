from fastapi import FastAPI, Request, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict
import os
from dotenv import load_dotenv

from backend.whatsapp import WhatsAppManager
from backend.prediction_engine import PredictMatch
from backend.learning_engine import update_model, LearningEngine
from backend.news import SportsNewsAggregator
from backend.live_data import update_live_data
from backend.analysis import PlayerTeamAnalysis

load_dotenv()

app = FastAPI(
    title="Sports-Jarvis AI",
    description="IA Esportiva com previsões em tempo real e integração WhatsApp",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

predictor = PredictMatch()
whatsapp_manager = WhatsAppManager()
news_aggregator = SportsNewsAggregator()
learning_engine = LearningEngine()
analysis = PlayerTeamAnalysis()

@app.on_event("startup")
async def startup_event():
    print("🚀 Sports-Jarvis AI iniciando...")
    update_live_data()
    print("✅ Sistema pronto!")

@app.get("/")
async def root():
    return {
        "message": "Sports-Jarvis AI - Sistema de Previsão Esportiva",
        "status": "online",
        "endpoints": {
            "prediction": "/predict",
            "team_analysis": "/analyze/team/{team_name}",
            "compare_teams": "/compare/{team1}/{team2}",
            "news": "/news",
            "whatsapp_webhook": "/whatsapp",
            "update_model": "/update-model",
            "live_matches": "/live"
        }
    }

@app.post("/predict")
async def predict_match(request: Request):
    try:
        body = await request.json()
        query = body.get('query', '')
        
        if not query:
            raise HTTPException(status_code=400, detail="Query parameter is required")
        
        prediction = predictor.get_prediction(query)
        
        return prediction
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analyze/team/{team_name}")
async def analyze_team(team_name: str):
    try:
        result = analysis.analyze_team_performance(team_name)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/compare/{team1}/{team2}")
async def compare_teams(team1: str, team2: str):
    try:
        result = analysis.compare_teams(team1, team2)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/news")
async def get_sports_news(query: str = "football", limit: int = 5):
    try:
        news = news_aggregator.get_latest_news(query=query, page_size=limit)
        return {"news": news, "count": len(news)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/news/team/{team_name}")
async def get_team_news(team_name: str):
    try:
        news = news_aggregator.get_team_news(team_name)
        return {"team": team_name, "news": news, "count": len(news)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/live")
async def get_live_matches():
    try:
        from backend.live_data import LiveDataManager
        manager = LiveDataManager()
        matches = manager.get_live_matches()
        
        formatted_matches = []
        for match in matches[:20]:
            formatted_matches.append({
                "home_team": match['teams']['home']['name'],
                "away_team": match['teams']['away']['name'],
                "score": f"{match['goals']['home']} - {match['goals']['away']}",
                "status": match['fixture']['status']['long'],
                "league": match['league']['name']
            })
        
        return {
            "live_matches": formatted_matches,
            "count": len(formatted_matches)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/today-matches")
async def get_today_matches():
    try:
        leagues = analysis.get_top_leagues_today()
        return {
            "leagues": leagues,
            "count": len(leagues)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/update-model")
async def update_ml_model():
    try:
        result = update_model()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/model/performance")
async def get_model_performance():
    try:
        performance = learning_engine.get_model_performance()
        return performance
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/webhook")
async def verify_webhook(request: Request):
    mode = request.query_params.get('hub.mode')
    token = request.query_params.get('hub.verify_token')
    challenge = request.query_params.get('hub.challenge')
    
    if mode and token and challenge:
        result = whatsapp_manager.verify_webhook(mode, token, challenge)
        if result:
            return Response(content=result, media_type="text/plain")
    
    raise HTTPException(status_code=403, detail="Forbidden")

@app.post("/whatsapp")
async def whatsapp_webhook(request: Request):
    try:
        body = await request.json()
        
        if body.get('object') == 'whatsapp_business_account':
            entry = body.get('entry', [])
            
            if entry:
                changes = entry[0].get('changes', [])
                
                if changes:
                    value = changes[0].get('value', {})
                    messages = value.get('messages', [])
                    
                    if messages:
                        message = messages[0]
                        sender = message.get('from')
                        text = message.get('text', {}).get('body', '')
                        
                        if text:
                            if text.lower().startswith('news'):
                                query = text[5:].strip() or 'football'
                                news = news_aggregator.get_latest_news(query=query, page_size=3)
                                response_text = news_aggregator.format_news_for_whatsapp(news)
                            else:
                                prediction = predictor.get_prediction(text)
                                response_text = whatsapp_manager.format_prediction_message(prediction)
                            
                            whatsapp_manager.send_message(sender, response_text)
        
        return {"status": "ok"}
    except Exception as e:
        print(f"Error processing WhatsApp webhook: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Sports-Jarvis AI",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
