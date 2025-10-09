import os
import requests
import random
import time
from typing import Dict, List
import streamlit as st
from dotenv import load_dotenv
import base64
from fastmcp import FastMCP
from browser_use import Browser 
import asyncio
import pyttsx3 as tts
import threading
import pygame
from gtts import gTTS
import io
import tempfile

# ==========================
# 🔐 Configurazione
# ==========================
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")


# ==========================
# TTS gogle voice 
# ==========================
class GoogleTTS:
    def __init__(self):
        try:
            pygame.mixer.quit()
            pygame.mixer.init(frequency=22050, size=16, channels=2, buffer=512)
            self.is_speaking = False
            self.current_file = None
            self.volume = 0.8
            print("✅ Audio system initialized")
        except Exception as e:
            print(f"❌ Audio init error: {e}")
            self.is_speaking = False
            self.current_file = None
            self.volume = 0.8

    def set_volume(self, volume: float):
        """Imposta il volume per pygame (0.0 a 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
        # Il volume si imposta su pygame.mixer.music, non su gTTS
        pygame.mixer.music.set_volume(self.volume)

    def speak_async(self, text: str, language: str='it'):
        '''riproduce il testo in italiano usando gogle tttts'''
        def run_tts():
            self.is_speaking = True
            try:
                # crea file audio temporamneo in memoria
                tts = gTTS(text=text, lang=language, slow=False)

                # salva in un file temporaneo
                with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                    tts.save(tmp_file.name)
                    temp_file_path = tmp_file.name
                    self.current_file = temp_file_path
                    print(f"✅ File creato: {temp_file_path}")
                
                # riproduzione con pygame
                pygame.mixer.music.load(temp_file_path)
                pygame.mixer.music.set_volume(self.volume)  # IMPOSTA IL VOLUME
                pygame.mixer.music.play()
                print("✅ Riproduzione iniziata")

                # ASPETTA CJE FINISCA LA RIPRODUZIONE
                while pygame.mixer.music.get_busy():
                    pygame.time.wait(100)
                print("✅ Riproduzione iniziata")
            
            except Exception as e:
                print(f"❌ Errore TTS: {e}")
                st.error(f"errore tts: {e}")
            finally:
                self.is_speaking = False
                time.sleep(0.5)

                if temp_file_path and os.path.exists(temp_file_path):
                    for attempt in range(3):
                        try:
                            os.unlink(temp_file_path)
                            print("✅ File temporaneo rimosso")
                            break
                        except PermissionError:
                            if attempt < 2:  # Non è l'ultimo tentativo
                                time.sleep(0.5)
                            else:
                                print("⚠️ Impossibile rimuovere file, sarà rimosso al prossimo avvio")
                self.current_file = None
               
        thread = threading.Thread(target=run_tts)
        thread.daemon = True
        thread.start()
    
    def stop(self):
        '''ferma la riproduzione'''
        try:
            pygame.mixer.music.stop()
            self.is_speaking = False
            print("✅ Riproduzione fermata")
        except Exception as e:
            print(f"❌ Errore stop: {e}")
    
    def is_available(self):
        '''verifica se  il tts è disponibile (controlla la connessione)'''
        try:
            response = requests.get("https://translate.google.com", timeout=5)
            return response.status_code == 200
        except:
            return False

        
    def check_audio_system():
        try:
            pygame.mixer.init()
            print(f"Driver audio: {pygame.mixer.get_driver()}")
            print(f"Dispositivi: {pygame.mixer.get_init()}")
            return True
        except Exception as e:
            print(f"Errore audio: {e}")
            return False
        
    def __del__(self):
        """Pulizia quando l'oggetto viene distrutto"""
        try:
            pygame.mixer.quit()
        except:
            pass


# ==========================
# 🛠️ Tool MCP 
# ==========================
mcp = FastMCP()

@mcp.tool()
async def web_browsing(query: str)  -> str:
    '''tool per la ricerca web su nonciclopedia'''

    browser = Browser(
            headless=True,
            disable_security=True,
            viewport={"width": 1280, "height": 720},
        )
    

    try:
        # implementazione con browser use
        search_url = f"https://nonciclopedia.org/wiki/Special:Search?search={query}"
        
        # browser use è asincrono, per questo usiamo await
        result = await browser.visit(search_url, timeout=60)

        # estrazione del contenuto della pagina
        content = result.text_content if hasattr(result, 'text_content') else str(result)
        
        # ritorna il contenuto della pagina
        return f"Risultato ricerca {query}:\n{content[:2000]}"
    
    except Exception as e:
        return f"Si è verificato un errore durante la ricerca: {str(e)}"
    
    finally:
        await browser.close()
        
@mcp.tool()
async def get_random_nonciclopedia_fact() -> str:
    '''tool per ottenere un fatto casuale da nonciclopedia'''
    browser = Browser(headless=True)
    try:
        result = await browser.visit("https://nonciclopedia.org/wiki/Special:Random", timeout=60)
        content = result.text_content if hasattr(result, 'text_content') else str(result)
        return f"Fatto casuale da nonciclopedia:\n{content[:2000]}"
    except Exception as e:
        return f" Errore: {str(e)}"
    finally:
        await browser.close()

# ==========================
# 🌐 Web Scraper --> file esterno mcp_server.py e mcp_tools.py
# ==========================
class NonciclopediaScraper:
    def __init__(self):
        self.mcp = FastMCP()
    
    async def search_article(self, topic: str) -> str:
        """Cerca articoli su Nonciclopedia e restituisce il contenuto"""
        try:
            # URL di ricerca approssimativa
            result = await web_browsing(topic)
            return result
            
        except Exception as e:
            return f"⚠️ Errore nel recupero dati: {str(e)}"
    async def get_random_fact(self) -> str:
        '''Ottiene informazioni casuali da non ciclopedia'''
        try:
            result = await get_random_nonciclopedia_fact()
            return result
        except Exception as e:
            return f"⚠️ Errore: {str(e)}"

# ==========================
# 🤖 Integrazione LLM
# ==========================
class LLMIntegration:
    def __init__(self, api_key: str,tts_manager: GoogleTTS =None, base_url: str = "https://api.openai.com/v1/chat/completions"):
        self.api_key = api_key
        self.base_url = base_url
        self.scraper = NonciclopediaScraper()
        self.tts = tts_manager 


    async def generate_response(self, user_input: str, emotional_state: str, use_web_search: bool, use_tts: bool = False) -> str:
        """Genera risposta con possibile integrazione web scraping"""
        
        # Se richiesto, cerca informazioni su Nonciclopedia
        web_content = ""
        if use_web_search and len(user_input.split()) <= 5:
            web_content = await self.scraper.search_article(user_input)
        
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

        if web_content and any(x in web_content for x in ["Risultato ricerca", "Fatto casuale"]):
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
        
        response_text = self._call_api(prompt)
        # tts time
        if use_tts and self.tts and response_text:
            # pulizia per il tts
            clean_text = self._clean_text_for_tts(response_text)
            self.tts.speak_async(clean_text)
        
        return response_text
    
    def _clean_text_for_tts(self, text: str) -> str:
        """Pulisce il testo per una migliore sintesi vocale"""
        # Rimuovi markdown e caratteri speciali
        import re
        clean = re.sub(r'\*|\#|\_|\[|\]|\(|\)', '', text)
        # Limita la lunghezza per performance
        return clean[:500]  # Massimo 500 caratteri per TTS


    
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
    # tts gogle
    use_tts = st.sidebar.checkbox("🔊 Sintesi Vocale Google", value=False)
    # volume bar
    if use_tts:
        volume = st.sidebar.slider(
            "🔊 Volume TTS",
            min_value=0.0,
            max_value=1.0,
            value=0.8,
            step=0.1
        )

        if 'tts_manager' in st.session_state:
            st.session_state.tts_manager.set_volume(volume)
             # Altrimenti salva il volume nelle session state per dopo
        else:
            st.session_state.pending_volume = volume

    if 'tts_manager' in st.session_state:
        if st.session_state.tts_manager.is_available():
            st.sidebar.success("✅ TTS Disponibile")
        else:
            st.sidebar.warning("🌐 TTS richiede internet")
    if st.sidebar.button("⏹️ Stop Voce"):
        if 'tts_manager' in st.session_state:
            st.session_state.tts_manager.stop()
    
    if st.sidebar.button("🎵 Test Audio"):
        test_text = "Ciao, questo è un test dell'audio"
        st.session_state.tts_manager.speak_async(test_text)

    if st.sidebar.button("🎵 Test Audio (Debug)"):
        if 'tts_manager' in st.session_state:
            # Test sistema audio
            st.session_state.tts_manager.check_audio_system()
            
            # Test con file locale
            try:
                test_text = "Test audio funzionante. Se mi senti, il sistema funziona."
                st.session_state.tts_manager.speak_async(test_text)
                st.sidebar.success("✅ Test avviato - controlla la console")
            except Exception as e:
                st.sidebar.error(f"❌ Errore test: {e}")
        
    # Immagini emotive (per implementazione futura)
    st.sidebar.markdown("### 🎭 Avatar Emotivo (Prossimamente)")
    st.sidebar.info("Avatar che cambia espressione in arrivo!")
    


    api_key = os.getenv("OPENAI_API_KEY")
    st.sidebar.write("🔑 Chiave caricata:", api_key if api_key else "❌ Nessuna chiave trovata")

    # Cronologia
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 💬 Cronologia Chat")
    clear_chat = st.sidebar.button("🧹 Cancella conversazione")
    
    return emotional_state, use_web_search,use_tts, clear_chat

def display_chat_history():
    """Mostra la cronologia della chat"""
    for sender, message in st.session_state.messages:
        if sender == "Tu":
            st.chat_message("user").write(message)
        else:
            st.chat_message("assistant").write(message)
    

def main():
    setup_page()
    emotional_state, use_web_search, use_tts, clear_chat = setup_sidebar()
    
    # initializzazione google tts manager
    if 'tts_manager' not in st.session_state:
        st.session_state.tts_manager = GoogleTTS()

    if 'pending_volume' in st.session_state:
            st.session_state.tts_manager.set_volume(st.session_state.pending_volume)

    # Inizializza session state
    if "messages" not in st.session_state or clear_chat:
        st.session_state.messages = []
        if clear_chat:
            st.rerun()
    
    if not api_key:
        st.error("❌ Chiave API mancante! Inseriscila nel file .env ")
        st.stop()
    
    # Inizializza LLM con tts
    llm = LLMIntegration(api_key, st.session_state.tts_manager)
    
    # Input utente
    user_input = st.chat_input("Condividi i tuoi pensieri...")
    
    if user_input:
        # Mostra messaggio utente
        st.chat_message("user").write(user_input)
        st.session_state.messages.append(("Tu", user_input))
        
        # Genera risposta
        with st.chat_message("assistant"):
            with st.spinner("🧠 Sta pensando..." + (" 🌐 Cercando online..." if use_web_search else "")):
                response = asyncio.run(llm.generate_response(user_input, emotional_state, use_web_search, use_tts))  # ⬅️ AGGIUNGI use_tts QUI
                st.write(response)
        
        
        if use_tts and st.session_state.tts_manager.is_speaking:
            st.info("🔊 L'AI sta parlando...")
            if st.button("⏹️ Interrompi", key="stop_tts"):
                st.session_state.tts_manager.stop()
                st.rerun()

        # Salva nella cronologia
        st.session_state.messages.append(("AI", response))
    
    # Mostra cronologia
    display_chat_history()
    
    # Footer con info
    st.markdown("---")
    st.markdown("💡 *Prova a chiedere informazioni su personaggi famosi o concetti psicologici per attivare la ricerca su Nonciclopedia!*")


if __name__ == "__main__":
    main()