import ccxt
import os
import sys
from dotenv import load_dotenv

# Força UTF-8
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("🕵️ PROVA REAL (Modo Síncrono)")
load_dotenv()

api_key = os.getenv("BINANCE_API_KEY")
secret = os.getenv("BINANCE_SECRET_KEY")

try:
    # Note: ccxt puro, sem .async_support
    exchange = ccxt.binance({
        'apiKey': api_key,
        'secret': secret,
        'options': {'defaultType': 'spot'}
    })
    
    # Sincroniza o relógio interno do CCXT com a Binance
    exchange.load_markets()
    
    print("\n⏳ Buscando saldo...")
    # Chamada direta e síncrona
    balance = exchange.fetch_balance({'type': 'spot'})
    usdt = balance.get('USDT', {}).get('free', 0.0)
    
    print(f"✅ SUCESSO ABSOLUTO!")
    print(f"💰 Saldo Livre: ${usdt:.2f} USDT")

except Exception as e:
    print(f"\n❌ FALHA: {e}")