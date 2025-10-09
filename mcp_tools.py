from fastmcp import FastMCP
import asyncio 
from browser_use import Browser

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