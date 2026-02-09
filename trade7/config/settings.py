import os
from dataclasses import dataclass
from typing import List
from dotenv import load_dotenv

load_dotenv()

@dataclass
class TradingConfig:
    """Objeto de configuração."""
    API_KEY: str = os.getenv("BINANCE_API_KEY", "")
    SECRET_KEY: str = os.getenv("BINANCE_SECRET_KEY", "")
    # Mude para False para ver os gráficos reais das Meme Coins
    SANDBOX_MODE: bool = str(os.getenv("BINANCE_SANDBOX_MODE", "True")).lower() == "true"
    
    # --- ESTRATÉGIA SMA + RSI ---
    TIMEFRAME: str = "1m"
    LIMIT_CANDLES: int = 100
    
    SMA_FAST: int = 13
    SMA_SLOW: int = 21
    
    # --- NOVAS VARIÁVEIS DO RSI (QUE FALTAVAM) ---
    RSI_PERIOD: int = 14       # Período padrão do RSI
    RSI_OVERBOUGHT: int = 70   # Nível de sobrecompra (acima disso não compra)

    # --- RISCO & TRAILING STOP ---
    STOP_LOSS_PCT: float = 0.02         # 2% de Perda Máxima Fixa
    
    TRAILING_ENABLE: bool = True
    TRAILING_ARMING_PCT: float = 0.015  # 1.5% Lucro -> Ativa Trailing
    TRAILING_OFFSET_PCT: float = 0.002  # 0.2% Recuo -> Vende

    MAX_CONCURRENT_TRADES: int = int(os.getenv("MAX_SLOTS", 3))
    TRADE_AMOUNT_USDT: float = float(os.getenv("TRADE_AMOUNT", 12.0))

    # --- LISTA DE MOEDAS ---
    PAIRS: List[str] = (
        "DOGE/USDT", "SHIB/USDT", "PEPE/USDT", 
        "FLOKI/USDT", "BONK/USDT", "WIF/USDT", 
        "MEME/USDT", "BOME/USDT", "PEOPLE/USDT"
    )

    def validate(self):
        if not self.API_KEY or not self.SECRET_KEY:
            raise ValueError("❌ API Key ou Secret Key não encontradas no .env")