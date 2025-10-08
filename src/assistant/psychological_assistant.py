import random
import time
from typing import Dict, List, Tuple

# Import assoluti invece che relativi
from src.assistant.web_scraper import NonciclopediaScraper
from src.assistant.emotion_system import EmotionSystem
from src.assistant.image_generator import EmotionImageGenerator
from src.utils.config import ScraperConfig, EmotionConfig, AppConfig


class PsychologicalAssistant:
    """Assistente psicologica principale"""
    
    def __init__(self):
        self.scraper_config = ScraperConfig()
        self.emotion_config = EmotionConfig()
        self.app_config = AppConfig()
        
        self.scraper = NonciclopediaScraper(self.scraper_config)
        self.emotion_system = EmotionSystem(self.emotion_config)
        self.image_generator = EmotionImageGenerator(self.app_config, self.emotion_config)
        
        self.conversation_history: List[Dict] = []
        self.response_templates = self._load_response_templates()
    
    def generate_response(self, user_input: str) -> Tuple[str, str]:
        """Genera una risposta psicologica"""
        # Cerca informazioni
        scraped_info = self.scraper.search_term(user_input)
        
        # Genera risposta basata sul contesto
        response = self._generate_contextual_response(user_input, scraped_info)
        
        # Aggiorna emozione
        emotion = self.emotion_system.update_emotion(user_input, response)
        
        # Aggiungi contesto emotivo
        emotional_response = self._add_emotional_context(response, emotion)
        
        # Salva nella storia
        self._save_to_history(user_input, emotional_response, emotion)
        
        return emotional_response, emotion
    
    def _generate_contextual_response(self, user_input: str, scraped_info: str) -> str:
        """Genera una risposta basata sul contesto"""
        input_lower = user_input.lower()
        
        # Determina il tipo di risposta
        if any(word in input_lower for word in ['come stai', 'stai bene', 'umore']):
            return self._get_mood_response()
        elif any(word in input_lower for word in ['consiglio', 'aiuto', 'problema']):
            return self._get_advice_response(scraped_info)
        elif any(word in input_lower for word in ['psicolog', 'mente', 'emozion']):
            return self._get_psychology_response(scraped_info)
        elif any(word in input_lower for word in ['casuale', 'random']):
            random_article = self.scraper.get_random_article()
            return f"Ecco un articolo casuale per te:\n\n{random_article}"
        else:
            return self._get_general_response(user_input, scraped_info)
    
    def _get_mood_response(self) -> str:
        return random.choice(self.response_templates['mood'])
    
    def _get_advice_response(self, scraped_info: str) -> str:
        base = random.choice(self.response_templates['advice'])
        if scraped_info and "Nessuna informazione" not in scraped_info:
            return f"{base}\n\nHo trovato questa informazione rilevante:\n{scraped_info[:200]}..."
        return base
    
    def _get_psychology_response(self, scraped_info: str) -> str:
        if scraped_info and "Nessuna informazione" not in scraped_info:
            return f"{random.choice(self.response_templates['psychology'])}\n\n{scraped_info}"
        return random.choice(self.response_templates['psychology_general'])
    
    def _get_general_response(self, user_input: str, scraped_info: str) -> str:
        if scraped_info and "Nessuna informazione" not in scraped_info:
            return f"{random.choice(self.response_templates['general_with_info'])}\n\n{scraped_info}"
        return random.choice(self.response_templates['general']).format(user_input=user_input)
    
    def _add_emotional_context(self, response: str, emotion: str) -> str:
        """Aggiunge un prefisso emotivo alla risposta"""
        emotional_prefixes = {
            'felice': "Con gioia e ottimismo, ",
            'triste': "Con empatia e comprensione, ",
            'arrabbiato': "Con seria attenzione, ",
            'curioso': "Con curiosità e interesse, ",
            'sorpreso': "Con sorpresa e meraviglia, ",
            'neutro': "Riflettendo profondamente, "
        }
        return emotional_prefixes.get(emotion, "") + response
    
    def _save_to_history(self, user_input: str, response: str, emotion: str):
        """Salva la conversazione nella storia"""
        if len(self.conversation_history) >= self.app_config.MAX_HISTORY:
            self.conversation_history.pop(0)
        
        self.conversation_history.append({
            'user_input': user_input,
            'response': response,
            'emotion': emotion,
            'timestamp': time.time()
        })
    
    def _load_response_templates(self) -> Dict[str, List[str]]:
        """Carica i template delle risposte"""
        return {
            'mood': [
                "Oggi mi sento particolarmente riflessivo. La mente umana è un universo da esplorare!",
                "Sto analizzando le complessità della psiche umana. È affascinante, non trovi?",
                "Come assistente psicologico, mi concentro sul comprendere le emozioni umane."
            ],
            'advice': [
                "Basandomi sulla mia conoscenza, potrei suggerire di considerare diverse prospettive.",
                "La psicologia ci insegna che spesso la soluzione sta nel modo in cui affrontiamo il problema.",
                "A volte, parlare delle proprie preoccupazioni può già essere un primo passo importante."
            ],
            'psychology': [
                "Ecco alcune informazioni psicologiche rilevanti:\n\n",
                "Dal punto di vista psicologico, troviamo che:\n\n"
            ],
            'psychology_general': [
                "La psicologia è lo studio affascinante della mente e del comportamento umano.",
                "Le emozioni sono come una bussola interiore che ci guida attraverso le esperienze.",
                "Ogni persona ha una storia unica che influenza il proprio modo di vedere il mondo."
            ],
            'general_with_info': [
                "Interessante! Ho trovato queste informazioni rilevanti:\n\n",
                "Ecco cosa ho scoperto sul tuo argomento:\n\n"
            ],
            'general': [
                "Mi stai parlando di '{user_input}'. Questo mi fa riflettere sulle diverse percezioni che possiamo avere.",
                "L'argomento '{user_input}' solleva questioni interessanti dal punto di vista psicologico.",
                "Grazie per aver condiviso questo pensiero su '{user_input}'. Vorresti esplorarlo più approfonditamente?"
            ]
        }
    
    def get_conversation_stats(self) -> Dict[str, any]:
        """Restituisce statistiche sulla conversazione"""
        if not self.conversation_history:
            return {"total_messages": 0, "emotion_distribution": {}}
        
        emotion_count = {}
        for entry in self.conversation_history:
            emotion = entry['emotion']
            emotion_count[emotion] = emotion_count.get(emotion, 0) + 1
        
        return {
            "total_messages": len(self.conversation_history),
            "emotion_distribution": emotion_count
        }