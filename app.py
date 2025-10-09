import os
import requests
import random
import time
from typing import Dict, List
import streamlit as st
from dotenv import load_dotenv
import base64
from bs4 import BeautifulSoup

# ==========================
# 🔐 Configurazione
# ==========================
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

# ==========================
# 🌐 Web Scraper
# ==========================
class NonciclopediaScraper:
    def __init__(self):
        self.base_url = "https://nonciclopedia.org"
    
    def search_article(self, topic: str) -> str:
        """Cerca articoli su Nonciclopedia e restituisce il contenuto"""
        try:
            # URL di ricerca approssimativa
            search_url = f"{self.base_url}/wiki/{topic.replace(' ', '_')}"
            
            response = requests.get(search_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Estrae il contenuto principale
            content_div = soup.find('div', {'id': 'mw-content-text'})
            if content_div:
                # Prende i primi 3 paragrafi
                paragraphs = content_div.find_all('p', limit=3)
                content = "\n".join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                
                if content:
                    return f"📚 Informazioni da Nonciclopedia su '{topic}':\n{content[:500]}..."
            
            return f"❌ Nessun articolo trovato su Nonciclopedia per: {topic}"
            
        except Exception as e:
            return f"⚠️ Errore nel recupero dati: {str(e)}"

# ==========================
# 🤖 Integrazione LLM
# ==========================
class LLMIntegration:
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1/chat/completions"):
        self.api_key = api_key
        self.base_url = base_url
        self.scraper = NonciclopediaScraper()

    def generate_response(self, user_input: str, emotional_state: str, use_web_search: bool) -> str:
        """Genera risposta con possibile integrazione web scraping"""
        
        # Se richiesto, cerca informazioni su Nonciclopedia
        web_content = ""
        if use_web_search and len(user_input.split()) <= 5:
            web_content = self.scraper.search_article(user_input)
        
        # Mappa stati emotivi
        style_map = {
            "Neutro": "Rispondi in modo neutro ma con una leggera ironia.",
            "Irriverente": "Rispondi in modo provocatorio, sarcastico e irriverente.",
            "Ironico": "Rispondi in modo ironico, brillante e divertente.",
            "Empatico": "Rispondi in modo empatico ma con un tocco ironico.",
            "Motivatore": "Rispondi con tono incoraggiante ma divertente e sarcastico."
        }
        
        emotional_style = style_map.get(emotional_state, style_map["Ironico"])
        
        # Costruisci il prompt
        if web_content and "Informazioni da Nonciclopedia" in web_content:
            prompt = f"""
            Sei uno psicologo ironico virtuale. {emotional_style}
            
            CONTESTO DAL WEB:
            {web_content}
            
            DOMANDA DELL'UTENTE: {user_input}
            
            Usa le informazioni dal web in modo creativo e ironico per rispondere alla domanda dell'utente.
            Sii divertente, sarcastico ma comunque utile.
            """
        else:
            prompt = f"""
            Sei uno psicologo ironico virtuale. {emotional_style}
            
            DOMANDA DELL'UTENTE: {user_input}
            
            Rispondi in modo ironico, divertente ma comunque con un fondo di verità psicologica.
            Non essere troppo serio, ma non essere completamente inutile.
            """
        
        return self._call_api(prompt)
    
    def _call_api(self, prompt: str) -> str:
        """Chiama l'API OpenAI"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.8,
            "max_tokens": 500
        }

        try:
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"].strip()
            elif response.status_code == 429:
                time.sleep(random.uniform(3, 6))
                error_data = response.json()
                error_type = error_data.get("error", {}).get("type")
                error_message = error_data.get("error", {}).get("message")
                return f"[Errore API LLM: 429]\nTipo: {error_type}\nDettagli: {error_message}"

            else:
                return f"[Errore API LLM: {response.status_code}]"
        except Exception as e:
            return f"[Errore LLM: {e}]"

# ==========================
# 🎨 Interfaccia Streamlit
# ==========================
def setup_page():
    st.set_page_config(
        page_title="Psicologo Ironico Virtuale",
        page_icon="🧠",
        layout="centered"
    )
    
    st.title("🧠 Psicologo Ironico Virtuale")
    st.caption("Un assistente che ti capisce... ma ti prende anche un po' in giro 😏 + 🌐 Nonciclopedia")

def setup_sidebar():
    st.sidebar.header("⚙️ Controllo dell'IA")
    
    # Stato emotivo
    emotional_state = st.sidebar.selectbox(
        "😶 Stato Emotivo dell'AI",
        ["Ironico", "Irriverente", "Empatico", "Motivatore", "Neutro"],
        index=0
    )
    
    # Ricerca web
    use_web_search = st.sidebar.checkbox("🌐 Cerca su Nonciclopedia", value=True)
    
    # TTS (per implementazione futura)
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔊 TTS (Prossimamente)")
    st.sidebar.info("Funzionalità testo-a-parola in arrivo!")
    
    # Immagini emotive (per implementazione futura)
    st.sidebar.markdown("### 🎭 Avatar Emotivo (Prossimamente)")
    st.sidebar.info("Avatar che cambia espressione in arrivo!")
    


    api_key = os.getenv("OPENAI_API_KEY")
    st.sidebar.write("🔑 Chiave caricata:", api_key if api_key else "❌ Nessuna chiave trovata")

    # Cronologia
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 💬 Cronologia Chat")
    clear_chat = st.sidebar.button("🧹 Cancella conversazione")
    
    return emotional_state, use_web_search, clear_chat

def display_chat_history():
    """Mostra la cronologia della chat"""
    for sender, message in st.session_state.messages:
        if sender == "Tu":
            st.chat_message("user").write(message)
        else:
            st.chat_message("assistant").write(message)

def main():
    setup_page()
    emotional_state, use_web_search, clear_chat = setup_sidebar()
    
    # Inizializza session state
    if "messages" not in st.session_state or clear_chat:
        st.session_state.messages = []
        if clear_chat:
            st.rerun()
    
    if not api_key:
        st.error("❌ Chiave API mancante! Inseriscila nel file .env")
        st.stop()
    
    # Inizializza LLM
    llm = LLMIntegration(api_key)
    
    # Input utente
    user_input = st.chat_input("Condividi i tuoi pensieri...")
    
    if user_input:
        # Mostra messaggio utente
        st.chat_message("user").write(user_input)
        st.session_state.messages.append(("Tu", user_input))
        
        # Genera risposta
        with st.chat_message("assistant"):
            with st.spinner("🧠 Sta pensando..." + (" 🌐 Cercando online..." if use_web_search else "")):
                response = llm.generate_response(user_input, emotional_state, use_web_search)
                st.write(response)
        
        # Salva nella cronologia
        st.session_state.messages.append(("AI", response))
    
    # Mostra cronologia
    display_chat_history()
    
    # Footer con info
    st.markdown("---")
    st.markdown("💡 *Prova a chiedere informazioni su personaggi famosi o concetti psicologici per attivare la ricerca su Nonciclopedia!*")

if __name__ == "__main__":
    main()