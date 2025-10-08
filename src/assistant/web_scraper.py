import requests
from bs4 import BeautifulSoup
import time
from typing import Optional, Dict, Any
from src.utils.config import ScraperConfig

class NonciclopediaScraper:
    """Classe per il web scraping di Nonciclopedia"""
    
    def __init__(self, config: ScraperConfig = None):
        self.config = config or ScraperConfig()
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': self.config.USER_AGENT})
    
    def search_term(self, term: str) -> str:
        """Cerca un termine su Nonciclopedia"""
        for attempt in range(self.config.MAX_RETRIES):
            try:
                search_url = f"{self.config.BASE_URL}/wiki/Speciale:Search"
                params = {'search': term, 'go': 'Vai'}
                
                response = self.session.get(search_url, params=params, timeout=self.config.TIMEOUT)
                
                if response.status_code == 200:
                    return self._parse_content(response.content)
                
            except Exception as e:
                if attempt == self.config.MAX_RETRIES - 1:
                    return f"Errore durante la ricerca: {str(e)}"
                time.sleep(1)
        
        return "Termine non trovato."
    
    def get_random_article(self) -> str:
        """Ottiene un articolo casuale"""
        try:
            random_url = f"{self.config.BASE_URL}/wiki/Speciale:PaginaCasuale"
            response = self.session.get(random_url, timeout=self.config.TIMEOUT)
            
            if response.status_code == 200:
                return self._parse_content(response.content, include_title=True)
            
        except Exception as e:
            return f"Errore: {str(e)}"
        
        return "Impossibile recuperare un articolo casuale."
    
    def _parse_content(self, html_content: bytes, include_title: bool = False) -> str:
        """Analizza il contenuto HTML e estrae il testo"""
        soup = BeautifulSoup(html_content, 'html.parser')
        content = soup.find('div', {'id': 'mw-content-text'})
        
        if not content:
            return "Nessun contenuto trovato."
        
        text_content = ""
        
        if include_title:
            title = soup.find('h1', {'class': 'firstHeading'})
            if title:
                text_content += f"**{title.text}**\n\n"
        
        paragraphs = content.find_all('p')
        for p in paragraphs[:3]:  # Prendi primi 3 paragrafi
            if p.text.strip():
                text_content += p.text + "\n\n"
        
        return text_content.strip() if text_content else "Nessuna informazione trovata."