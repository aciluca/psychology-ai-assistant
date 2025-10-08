import streamlit as st
import sys
import os

# Aggiungi il path src al sistema
current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, current_dir)

from src.assistant.psychological_assistant import PsychologicalAssistant

class StreamlitInterface:
    """Interfaccia Streamlit per l'assistente psicologico"""
    
    def __init__(self):
        self.assistant = PsychologicalAssistant()
        self.setup_page()
    
    def setup_page(self):
        """Configura la pagina Streamlit"""
        st.set_page_config(
            page_title="Assistente Psicologico AI",
            page_icon="🧠",
            layout="wide"
        )
    
    def run(self):
        """Esegue l'applicazione Streamlit"""
        st.title("🧠 Assistente Psicologico AI")
        st.markdown("""
        Un assistente che combina psicologia, web scraping e intelligenza artificiale 
        per fornire risposte emotivamente consapevoli.
        """)
        
        # Inizializza session state
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        
        self._render_sidebar()
        self._render_chat_interface()
    
    def _render_sidebar(self):
        """Renderizza la sidebar"""
        with st.sidebar:
            st.header("🎛️ Controlli")
            
            if st.button("🔄 Resetta Conversazione"):
                st.session_state.messages = []
                self.assistant.conversation_history = []
                st.rerun()
            
            st.subheader("😊 Stato Emozionale")
            current_emotion = self.assistant.emotion_system.current_emotion
            st.write(f"**Emozione:** {current_emotion}")
            
            # Immagine emozione
            emotion_img = self.assistant.image_generator.create_emotion_face(current_emotion)
            st.image(emotion_img, caption=f"Stato: {current_emotion}", use_column_width=True)
            
            # Statistiche
            st.subheader("📊 Statistiche")
            stats = self.assistant.get_conversation_stats()
            st.write(f"**Messaggi:** {stats['total_messages']}")
            
            if st.button("🎲 Articolo Casuale"):
                random_article = self.assistant.scraper.get_random_article()
                emotion_img = self.assistant.image_generator.create_emotion_face('curioso')
                
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": f"📚 **Articolo casuale:**\n\n{random_article}",
                    "emotion": "curioso",
                    "image": emotion_img
                })
                st.rerun()
    
    def _render_chat_interface(self):
        """Renderizza l'interfaccia della chat"""
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("💬 Chat")
            
            # Mostra messaggi
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
                    if message["role"] == "assistant":
                        st.caption(f"😊 Emozione: {message['emotion']}")
                        if "image" in message:
                            st.image(message["image"], width=100)
            
            # Input utente
            if prompt := st.chat_input("Scrivi il tuo messaggio..."):
                self._process_user_input(prompt)
        
        with col2:
            self._render_emotion_panel()
    
    def _process_user_input(self, prompt: str):
        """Processa l'input dell'utente"""
        # Aggiungi messaggio utente
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Genera risposta
        with st.chat_message("assistant"):
            with st.spinner("🔍 Analizzando e rispondendo..."):
                response, emotion = self.assistant.generate_response(prompt)
                emotion_img = self.assistant.image_generator.create_emotion_face(emotion)
                
                # Mostra risposta
                st.write(response)
                st.caption(f"😊 Emozione: {emotion}")
                st.image(emotion_img, width=100)
                
                # Salva messaggio
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": response,
                    "emotion": emotion,
                    "image": emotion_img
                })
    
    def _render_emotion_panel(self):
        """Renderizza il pannello delle emozioni"""
        st.subheader("📈 Emozioni Recenti")
        
        current_emotion = self.assistant.emotion_system.current_emotion
        emotion_img = self.assistant.image_generator.create_emotion_face(current_emotion)
        st.image(emotion_img, caption=f"Attuale: {current_emotion}", use_column_width=True)
        
        # Storico emozioni
        if self.assistant.conversation_history:
            st.subheader("📋 Storico Emozioni")
            recent_emotions = self.assistant.emotion_system.get_emotion_history(5)
            
            for emotion in set(recent_emotions):
                count = recent_emotions.count(emotion)
                st.write(f"{emotion}: {'█' * count} ({count})")

def main():
    """Funzione principale per eseguire l'app Streamlit"""
    app = StreamlitInterface()
    app.run()

if __name__ == "__main__":
    main()