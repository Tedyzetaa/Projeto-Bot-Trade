# config.py

import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env
load_dotenv()

# --- Chaves API da Binance ---
BINANCE_API_KEY = os.getenv('BINANCE_API_KEY')
BINANCE_SECRET_KEY = os.getenv('BINANCE_SECRET_KEY')

# --- Configurações de Trading ---
SYMBOL = os.getenv('SYMBOL', 'BTCUSDT') # Par de trading (ex: BTCUSDT)
INTERVAL = os.getenv('INTERVAL', '1h') # Intervalo da vela (ex: 1m, 5m, 1h, 1d)

# --- Configurações da Estratégia RSI ---
RSI_PERIOD = int(os.getenv('RSI_PERIOD', 14)) # Período do RSI
RSI_OVERBOUGHT = int(os.getenv('RSI_OVERBOUGHT', 70)) # Nível de sobrecompra
RSI_OVERSOLD = int(os.getenv('RSI_OVERSOLD', 30)) # Nível de sobrevenda

# --- Configurações de Ordem ---
TRADE_QUANTITY = float(os.getenv('TRADE_QUANTITY', 0.0001)) # Quantidade para cada trade

# --- Configurações do Bot ---
CHECK_INTERVAL_SECONDS = int(os.getenv('CHECK_INTERVAL_SECONDS', 60)) # Tempo entre verificações (segundos)

# Validação básica das chaves API
if not BINANCE_API_KEY or not BINANCE_SECRET_KEY:
    raise ValueError("As chaves BINANCE_API_KEY e BINANCE_SECRET_KEY devem ser configuradas no arquivo .env")

print("Configurações carregadas com sucesso.")