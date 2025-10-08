import streamlit as st
import requests
from bs4 import BeautifulSoup
import random
import time
from PIL import Image, ImageDraw
from typing import Dict, List, Tuple, Any
import sys
import os

# ========== CONFIGURAZIONE ==========
class ScraperConfig:
    BASE_URL = "https://nonciclopedia.org"
    TIMEOUT = 10
    USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    MAX_RETRIES = 3

class EmotionConfig:
    EMOTIONS = {
        'felice': {'level': 0.5, 'color': (255, 255, 0), 'trigger_words': ['felice', 'gioia', 'bello', 'contento']},
        'triste': {'level': 0.3, 'color': (0, 0, 255), 'trigger_words': ['triste', 'male', 'problema', 'depresso']},
        'arrabbiato': {'level': 0.2, 'color': (255, 0, 0), 'trigger_words': ['arrabbiato', 'odio', 'rabbia', 'incazzato']},
        'neutro': {'level': 0.5, 'color': (128, 128, 128), 'trigger_words': []},
        'curioso': {'level': 0.6, 'color': (0, 255, 0), 'trigger_words': ['perché', 'come', '?', 'chiedo']},
        'sorpreso': {'level': 0.7, 'color': (255, 165, 0), 'trigger_words': ['wow', 'incredibile', '!', 'sorpresa']}
    }

class AppConfig:
    IMAGE_SIZE = (200, 200)
    MAX_HISTORY = 100

# ========== WEB SCRAPER ==========
class NonciclopediaScraper:
    def __init__(self, config: ScraperConfig = None):
        self.config = config or ScraperConfig()
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': self.config.USER_AGENT})
    
    def search_term(self, term: str) -> str:
        for attempt in range(self.config.MAX_RETRIES):
            try:
                search_url = f"{self.config.BASE_URL}/wiki/Speciale:Search"
                params = {'search': term, 'go': 'Vai'}
                
                response = self.session.get(search_url, params=params, timeout=self.config.TIMEOUT)
                
                if response.status_code == 200:
                    return self._parse_content(response.content)
                
            except Exception as e:
                if attempt == self.config.MAX_RETRIES - 1:
                    return f"Informazione non disponibile per: {term}"
                time.sleep(1)
        
        return "Termine non trovato."
    
    def get_random_article(self) -> str:
        try:
            random_url = f"{self.config.BASE_URL}/wiki/Speciale:PaginaCasuale"
            response = self.session.get(random_url, timeout=self.config.TIMEOUT)
            
            if response.status_code == 200:
                return self._parse_content(response.content, include_title=True)
            
        except Exception as e:
            return f"Errore: {str(e)}"
        
        return "Impossibile recuperare un articolo casuale."
    
    def _parse_content(self, html_content: bytes, include_title: bool = False) -> str:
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
        for p in paragraphs[:3]:
            if p.text.strip():
                text_content += p.text + "\n\n"
        
        return text_content.strip() if text_content else "Nessuna informazione trovata."

# ========== SISTEMA EMOZIONI ==========
class EmotionSystem:
    def __init__(self, config: EmotionConfig = None):
        self.config = config or EmotionConfig()
        self.current_emotion = 'neutro'
        self.emotion_history: List[Tuple[str, float]] = []
    
    def analyze_text_emotion(self, text: str) -> Dict[str, float]:
        text_lower = text.lower()
        emotion_scores = {emotion: 0.0 for emotion in self.config.EMOTIONS.keys()}
        
        for emotion, data in self.config.EMOTIONS.items():
            for word in data['trigger_words']:
                if word in text_lower:
                    emotion_scores[emotion] += 1.0
        
        if '!' in text:
            emotion_scores['sorpreso'] += 1.5
        if '?' in text:
            emotion_scores['curioso'] += 1.0
        
        if len(text.split()) > 20:
            emotion_scores['curioso'] += 0.5
        
        return emotion_scores
    
    def update_emotion(self, user_input: str, ai_response: str) -> str:
        input_scores = self.analyze_text_emotion(user_input)
        response_scores = self.analyze_text_emotion(ai_response)
        
        total_scores = {}
        for emotion in input_scores.keys():
            total_scores[emotion] = input_scores[emotion] + response_scores[emotion] * 0.5
        
        if sum(total_scores.values()) == 0:
            self.current_emotion = 'neutro'
        else:
            self.current_emotion = max(total_scores.items(), key=lambda x: x[1])[0]
        
        self.emotion_history.append((self.current_emotion, len(self.emotion_history)))
        
        return self.current_emotion
    
    def get_emotion_color(self) -> Tuple[int, int, int]:
        return self.config.EMOTIONS[self.current_emotion]['color']
    
    def get_emotion_history(self, limit: int = 10) -> List[str]:
        return [emotion for emotion, _ in self.emotion_history[-limit:]]

# ========== GENERATORE IMMAGINI ==========
class EmotionImageGenerator:
    def __init__(self, app_config: AppConfig = None, emotion_config: EmotionConfig = None):
        self.app_config = app_config or AppConfig()
        self.emotion_config = emotion_config or EmotionConfig()
    
    def create_emotion_face(self, emotion: str) -> Image.Image:
        img = Image.new('RGB', self.app_config.IMAGE_SIZE, color='lightblue')
        draw = ImageDraw.Draw(img)
        
        bg_color = self.emotion_config.EMOTIONS[emotion]['color']
        img = Image.new('RGB', self.app_config.IMAGE_SIZE, color=bg_color)
        draw = ImageDraw.Draw(img)
        
        self._draw_face(draw, emotion)
        
        return img
    
    def _draw_face(self, draw: ImageDraw.Draw, emotion: str):
        width, height = self.app_config.IMAGE_SIZE
        
        face_color = (255, 220, 177)
        face_margin = 50
        draw.ellipse([
            face_margin, face_margin, 
            width - face_margin, height - face_margin
        ], fill=face_color, outline='black', width=2)
        
        self._draw_eyes(draw, emotion)
        self._draw_mouth(draw, emotion)
        self._draw_eyebrows(draw, emotion)
    
    def _draw_eyes(self, draw: ImageDraw.Draw, emotion: str):
        width, height = self.app_config.IMAGE_SIZE
        
        left_eye = [width//2 - 30, height//2 - 10, width//2 - 15, height//2 + 5]
        right_eye = [width//2 + 15, height//2 - 10, width//2 + 30, height//2 + 5]
        
        draw.ellipse(left_eye, fill='white', outline='black', width=1)
        draw.ellipse(right_eye, fill='white', outline='black', width=1)
        
        pupil_offset = self._get_pupil_offset(emotion)
        draw.ellipse([left_eye[0] + 5 + pupil_offset[0], left_eye[1] + 3, 
                     left_eye[0] + 10 + pupil_offset[0], left_eye[1] + 8], fill='black')
        draw.ellipse([right_eye[0] + 5 + pupil_offset[0], right_eye[1] + 3, 
                     right_eye[0] + 10 + pupil_offset[0], right_eye[1] + 8], fill='black')
    
    def _draw_mouth(self, draw: ImageDraw.Draw, emotion: str):
        width, height = self.app_config.IMAGE_SIZE
        
        mouth_positions = {
            'felice': ('arc', [width//2 - 30, height//2 + 20, width//2 + 30, height//2 + 50], 0, 180),
            'triste': ('arc', [width//2 - 30, height//2 + 40, width//2 + 30, height//2 + 70], 180, 360),
            'arrabbiato': ('line', [width//2 - 20, height//2 + 35, width//2 + 20, height//2 + 35], 0, 0),
            'sorpreso': ('ellipse', [width//2 - 15, height//2 + 30, width//2 + 15, height//2 + 40], 0, 0),
            'curioso': ('arc', [width//2 - 20, height//2 + 30, width//2 + 20, height//2 + 45], 0, 180),
            'neutro': ('line', [width//2 - 25, height//2 + 35, width//2 + 25, height//2 + 35], 0, 0)
        }
        
        mouth_type, coords, start, end = mouth_positions.get(emotion, mouth_positions['neutro'])
        
        if mouth_type == 'arc':
            draw.arc(coords, start=start, end=end, fill='black', width=3)
        elif mouth_type == 'line':
            draw.line(coords, fill='black', width=3)
        elif mouth_type == 'ellipse':
            draw.ellipse(coords, fill='black')
    
    def _draw_eyebrows(self, draw: ImageDraw.Draw, emotion: str):
        width, height = self.app_config.IMAGE_SIZE
        
        eyebrow_positions = {
            'felice': ([width//2 - 35, height//2 - 25, width//2 - 20, height//2 - 20],
                      [width//2 + 20, height//2 - 20, width//2 + 35, height//2 - 25]),
            'arrabbiato': ([width//2 - 35, height//2 - 15, width//2 - 20, height//2 - 20],
                          [width//2 + 20, height//2 - 20, width//2 + 35, height//2 - 15]),
            'triste': ([width//2 - 35, height//2 - 20, width//2 - 20, height//2 - 25],
                      [width//2 + 20, height//2 - 25, width//2 + 35, height//2 - 20]),
            'neutro': ([width//2 - 35, height//2 - 20, width//2 - 20, height//2 - 20],
                      [width//2 + 20, height//2 - 20, width//2 + 35, height//2 - 20])
        }
        
        left_brow, right_brow = eyebrow_positions.get(emotion, eyebrow_positions['neutro'])
        draw.line(left_brow, fill='black', width=3)
        draw.line(right_brow, fill='black', width=3)
    
    def _get_pupil_offset(self, emotion: str) -> Tuple[int, int]:
        offsets = {
            'curioso': (2, 0),
            'sorpreso': (0, -2),
            'triste': (0, 2),
            'felice': (0, -1),
            'arrabbiato': (-1, 0),
            'neutro': (0, 0)
        }
        return offsets.get(emotion, (0, 0))

# ========== ASSISTENTE PRINCIPALE ==========
class PsychologicalAssistant:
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
        scraped_info = self.scraper.search_term(user_input)
        response = self._generate_contextual_response(user_input, scraped_info)
        emotion = self.emotion_system.update_emotion(user_input, response)
        emotional_response = self._add_emotional_context(response, emotion)
        self._save_to_history(user_input, emotional_response, emotion)
        
        return emotional_response, emotion
    
    def _generate_contextual_response(self, user_input: str, scraped_info: str) -> str:
        input_lower = user_input.lower()
        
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
        responses = [
            "Oggi mi sento particolarmente riflessivo. La mente umana è un universo da esplorare!",
            "Sto analizzando le complessità della psiche umana. È affascinante, non trovi?",
            "Come assistente psicologico, mi concentro sul comprendere le emozioni umane."
        ]
        return random.choice(responses)
    
    def _get_advice_response(self, scraped_info: str) -> str:
        base_responses = [
            "Basandomi sulla mia conoscenza, potrei suggerire di considerare diverse prospettive.",
            "La psicologia ci insegna che spesso la soluzione sta nel modo in cui affrontiamo il problema.",
            "A volte, parlare delle proprie preoccupazioni può già essere un primo passo importante."
        ]
        
        if scraped_info and "non disponibile" not in scraped_info:
            return f"{random.choice(base_responses)}\n\nHo trovato questa informazione rilevante:\n{scraped_info[:200]}..."
        return random.choice(base_responses)
    
    def _get_psychology_response(self, scraped_info: str) -> str:
        if scraped_info and "non disponibile" not in scraped_info:
            return f"Ecco alcune informazioni psicologiche rilevanti:\n\n{scraped_info}"
        return "La psicologia è lo studio affascinante della mente e del comportamento umano. C'è qualche aspetto specifico che ti interessa?"
    
    def _get_general_response(self, user_input: str, scraped_info: str) -> str:
        if scraped_info and "non disponibile" not in scraped_info:
            return f"Interessante! Ho trovato queste informazioni su '{user_input}':\n\n{scraped_info}"
        
        responses = [
            f"Mi stai parlando di '{user_input}'. Questo mi fa riflettere sulle diverse percezioni che possiamo avere.",
            f"L'argomento '{user_input}' solleva questioni interessanti dal punto di vista psicologico.",
            f"Grazie per aver condiviso questo pensiero su '{user_input}'. Vorresti esplorarlo più approfonditamente?"
        ]
        return random.choice(responses)
    
    def _add_emotional_context(self, response: str, emotion: str) -> str:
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
        if len(self.conversation_history) >= self.app_config.MAX_HISTORY:
            self.conversation_history.pop(0)
        
        self.conversation_history.append({
            'user_input': user_input,
            'response': response,
            'emotion': emotion,
            'timestamp': time.time()
        })
    
    def _load_response_templates(self) -> Dict[str, List[str]]:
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
            ]
        }
    
    def get_conversation_stats(self) -> Dict[str, any]:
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

# ========== INTERFACCIA STREAMLIT ==========
def main():
    st.set_page_config(
        page_title="Assistente Psicologico AI",
        page_icon="🧠",
        layout="wide"
    )
    
    st.title("🧠 Assistente Psicologico AI")
    st.markdown("""
    Un assistente che combina psicologia, web scraping e intelligenza artificiale 
    per fornire risposte emotivamente consapevoli.
    """)
    
    # Inizializza l'assistente
    if 'assistant' not in st.session_state:
        st.session_state.assistant = PsychologicalAssistant()
    
    # Inizializza i messaggi
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    # Sidebar
    with st.sidebar:
        st.header("🎛️ Controlli")
        
        if st.button("🔄 Resetta Conversazione"):
            st.session_state.messages = []
            st.session_state.assistant.conversation_history = []
            st.rerun()
        
        st.subheader("😊 Stato Emozionale")
        current_emotion = st.session_state.assistant.emotion_system.current_emotion
        st.write(f"**Emozione:** {current_emotion}")
        
        emotion_img = st.session_state.assistant.image_generator.create_emotion_face(current_emotion)
        st.image(emotion_img, caption=f"Stato: {current_emotion}", use_column_width=True)
        
        st.subheader("📊 Statistiche")
        stats = st.session_state.assistant.get_conversation_stats()
        st.write(f"**Messaggi:** {stats['total_messages']}")
        
        if st.button("🎲 Articolo Casuale"):
            random_article = st.session_state.assistant.scraper.get_random_article()
            emotion_img = st.session_state.assistant.image_generator.create_emotion_face('curioso')
            
            st.session_state.messages.append({
                "role": "assistant", 
                "content": f"📚 **Articolo casuale:**\n\n{random_article}",
                "emotion": "curioso",
                "image": emotion_img
            })
            st.rerun()
    
    # Area chat principale - SENZA COLUMNS per l'input
    st.subheader("💬 Chat")
    
    # Mostra messaggi precedenti
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
            if message["role"] == "assistant" and "emotion" in message:
                st.caption(f"😊 Emozione: {message['emotion']}")
                if "image" in message:
                    st.image(message["image"], width=100)
    
    # Input utente - FUORI da qualsiasi colonna/container
    if prompt := st.chat_input("Scrivi il tuo messaggio..."):
        # Aggiungi messaggio utente
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        # Genera risposta
        with st.chat_message("assistant"):
            with st.spinner("🔍 Analizzando e rispondendo..."):
                response, emotion = st.session_state.assistant.generate_response(prompt)
                emotion_img = st.session_state.assistant.image_generator.create_emotion_face(emotion)
                
                # Mostra risposta
                st.write(response)
                st.caption(f"😊 Emozione: {emotion}")
                st.image(emotion_img, width=100)
                
                # Aggiorna messaggi
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": response,
                    "emotion": emotion,
                    "image": emotion_img
                })
    
    # Pannello emozioni in una colonna separata (solo per visualizzazione)
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Emozione Corrente")
        current_emotion = st.session_state.assistant.emotion_system.current_emotion
        emotion_img = st.session_state.assistant.image_generator.create_emotion_face(current_emotion)
        st.image(emotion_img, caption=f"Attuale: {current_emotion}", use_column_width=True)
    
    with col2:
        # Storico emozioni
        if st.session_state.assistant.conversation_history:
            st.subheader("📋 Storico Emozioni")
            recent_emotions = st.session_state.assistant.emotion_system.get_emotion_history(5)
            
            for emotion in set(recent_emotions):
                count = recent_emotions.count(emotion)
                st.write(f"{emotion}: {'█' * count} ({count})")

if __name__ == "__main__":
    main()