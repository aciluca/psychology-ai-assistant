from typing import Dict, List, Tuple
import re
from src.utils.config import EmotionConfig

class EmotionSystem:
    """Sistema di gestione delle emozioni"""
    
    def __init__(self, config: EmotionConfig = None):
        self.config = config or EmotionConfig()
        self.current_emotion = 'neutro'
        self.emotion_history: List[Tuple[str, float]] = []
    
    def analyze_text_emotion(self, text: str) -> Dict[str, float]:
        """Analizza il testo e restituisce i punteggi delle emozioni"""
        text_lower = text.lower()
        emotion_scores = {emotion: 0.0 for emotion in self.config.EMOTIONS.keys()}
        
        # Analisi per parole trigger
        for emotion, data in self.config.EMOTIONS.items():
            for word in data['trigger_words']:
                if word in text_lower:
                    emotion_scores[emotion] += 1.0
        
        # Analisi per punteggiatura
        if '!' in text:
            emotion_scores['sorpreso'] += 1.5
        if '?' in text:
            emotion_scores['curioso'] += 1.0
        
        # Analisi per lunghezza del testo
        if len(text.split()) > 20:
            emotion_scores['curioso'] += 0.5
        
        return emotion_scores
    
    def update_emotion(self, user_input: str, ai_response: str) -> str:
        """Aggiorna l'emozione corrente basata sulla conversazione"""
        input_scores = self.analyze_text_emotion(user_input)
        response_scores = self.analyze_text_emotion(ai_response)
        
        # Combina i punteggi
        total_scores = {}
        for emotion in input_scores.keys():
            total_scores[emotion] = input_scores[emotion] + response_scores[emotion] * 0.5
        
        # Determina emozione dominante
        if sum(total_scores.values()) == 0:
            self.current_emotion = 'neutro'
        else:
            self.current_emotion = max(total_scores.items(), key=lambda x: x[1])[0]
        
        # Aggiorna storico
        self.emotion_history.append((self.current_emotion, len(self.emotion_history)))
        
        return self.current_emotion
    
    def get_emotion_color(self) -> Tuple[int, int, int]:
        """Restituisce il colore associato all'emozione corrente"""
        return self.config.EMOTIONS[self.current_emotion]['color']
    
    def get_emotion_history(self, limit: int = 10) -> List[str]:
        """Restituisce le ultime emozioni"""
        return [emotion for emotion, _ in self.emotion_history[-limit:]]