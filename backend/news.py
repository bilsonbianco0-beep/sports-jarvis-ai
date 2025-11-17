import requests
from typing import List, Dict
from datetime import datetime, timedelta
from backend.config import config

class SportsNewsAggregator:
    def __init__(self):
        self.base_url = "https://newsapi.org/v2"
        self.api_key = config.news_api_key
        self.is_configured = config.is_news_configured
    
    def get_latest_news(self, query: str = "football", language: str = "en", 
                       page_size: int = 5) -> List[Dict]:
        if not self.is_configured:
            return self._get_demo_news()
            
        try:
            endpoint = f"{self.base_url}/everything"
            
            from_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
            
            params = {
                'q': query,
                'language': language,
                'sortBy': 'publishedAt',
                'from': from_date,
                'pageSize': page_size,
                'apiKey': self.api_key
            }
            
            response = requests.get(endpoint, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                articles = data.get('articles', [])
                
                formatted_news = []
                for article in articles:
                    formatted_news.append({
                        'title': article.get('title', 'Sem título'),
                        'description': article.get('description', 'Sem descrição'),
                        'source': article.get('source', {}).get('name', 'Desconhecido'),
                        'url': article.get('url', ''),
                        'published_at': article.get('publishedAt', ''),
                        'image': article.get('urlToImage', '')
                    })
                
                return formatted_news
            elif response.status_code >= 400:
                print(f"NewsAPI erro {response.status_code}")
                return self._get_demo_news()
            else:
                return self._get_demo_news()
                
        except Exception as e:
            print(f"Erro ao buscar notícias: {e}")
            return self._get_demo_news()
    
    def get_team_news(self, team_name: str, page_size: int = 5) -> List[Dict]:
        query = f"{team_name} football OR soccer"
        return self.get_latest_news(query=query, page_size=page_size)
    
    def get_match_news(self, team1: str, team2: str) -> List[Dict]:
        query = f"{team1} vs {team2} OR {team1} {team2} football"
        return self.get_latest_news(query=query, page_size=3)
    
    def _get_demo_news(self) -> List[Dict]:
        return [
            {
                'title': 'Notícias esportivas em tempo real',
                'description': 'Configure a API_KEY do NewsAPI para ver notícias reais',
                'source': 'Sports-Jarvis AI',
                'url': '#',
                'published_at': datetime.now().isoformat(),
                'image': ''
            }
        ]
    
    def format_news_for_whatsapp(self, news_list: List[Dict]) -> str:
        if not news_list:
            return "📰 Nenhuma notícia disponível no momento."
        
        message = "📰 *ÚLTIMAS NOTÍCIAS*\n\n"
        
        for idx, news in enumerate(news_list, 1):
            message += f"{idx}. *{news['title']}*\n"
            if news['description']:
                message += f"   {news['description'][:100]}...\n"
            message += f"   📅 {news['published_at'][:10]}\n"
            message += f"   🔗 {news['url']}\n\n"
        
        return message
