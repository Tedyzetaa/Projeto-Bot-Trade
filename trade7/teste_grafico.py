import ccxt
import sys
import pandas as pd
from dotenv import load_dotenv
import os

# Configuração de Encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("📊 DIAGNÓSTICO DE GRÁFICOS (CANDLES)")
print("-" * 40)

load_dotenv()

# Tenta conectar sem chaves (Dados públicos não precisam de chave)
exchange = ccxt.binance({
    'enableRateLimit': True,
    'options': {'defaultType': 'spot'}
})
exchange.set_sandbox_mode(False) # Modo Real

pairs_to_test = ["DOGE/USDT", "SHIB/USDT", "BTC/USDT"]

for symbol in pairs_to_test:
    print(f"\n🔎 Testando par: {symbol} ...")
    try:
        # Tenta baixar 5 candles de 1 minuto
        candles = exchange.fetch_ohlcv(symbol, '1m', limit=5)
        
        if candles and len(candles) > 0:
            print(f"✅ SUCESSO! Recebido {len(candles)} candles.")
            # Mostra o último para garantir que os dados são reais
            last = candles[-1]
            # Time, Open, High, Low, Close, Vol
            print(f"   Último Preço: ${last[4]}")
            print(f"   Timestamp: {last[0]}")
        else:
            print("⚠️ AVISO: A Binance retornou uma lista vazia [] (Sem dados).")
            
    except ccxt.BadSymbol:
        print(f"❌ ERRO DE SÍMBOLO: O par {symbol} não existe na Binance.")
    except ccxt.NetworkError as e:
        print(f"❌ ERRO DE REDE: {e}")
    except Exception as e:
        print(f"❌ ERRO GENÉRICO: {e}")

print("-" * 40)
print("Fim do teste.")