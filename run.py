#!/usr/bin/env python3
"""
Script principale per eseguire l'Assistente Psicologico AI
"""

import sys
import os

# Aggiungi la cartella src al path in modo assoluto
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'src'))

def main():
    """Funzione principale"""
    try:
        print("🚀 Avvio Assistente Psicologico AI...")
        print("📊 L'applicazione si aprirà nel browser")
        
        # Import diretto senza import relativi
        from src.interface.streamlit_app import StreamlitInterface
        
        app = StreamlitInterface()
        app.run()
        
    except ImportError as e:
        print(f"❌ Errore nell'importazione: {e}")
        print("💡 Possibili soluzioni:")
        print("   1. Assicurati di aver installato tutte le dipendenze")
        print("   2. Verifica la struttura delle cartelle")
        print("   3. Controlla che tutti i file __init__.py siano presenti")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    except Exception as e:
        print(f"❌ Errore imprevisto: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()