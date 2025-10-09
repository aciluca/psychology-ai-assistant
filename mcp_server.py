import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mcp_tools import mcp

def main():
    '''Avvia il server MCP'''
    print("🚀 Avvio Server MCP Nonciclopedia Tools...", file=sys.stderr)

    mcp.run(transport='stdio')

if __name__ == "__main__":
    main()