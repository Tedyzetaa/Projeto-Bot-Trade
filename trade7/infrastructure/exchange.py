import ccxt
import time
from typing import Optional, List
from utils.logger import setup_logger

log = setup_logger()

class BinanceAdapter:
    """
    Wrapper Síncrono para o CCXT. 
    Estável e validado no Windows.
    """
    def __init__(self, api_key: str, secret: str, sandbox: bool = False):
        self.exchange = ccxt.binance({
            'apiKey': api_key,
            'secret': secret,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'spot', 
                'adjustForTimeDifference': True
            }
        })
        
        if sandbox:
            self.exchange.set_sandbox_mode(True)
            log.warning("⚠️ MODO SANDBOX ATIVADO")

    def close(self):
        pass # Não é necessário em modo sync

    def fetch_balance(self) -> float:
        try:
            # Busca direta e síncrona
            balance = self.exchange.fetch_balance({'type': 'spot'})
            return float(balance.get('USDT', {}).get('free', 0.0))
        except Exception as e:
            log.error(f"Erro ao buscar saldo: {e}")
            return 0.0

    def fetch_candles(self, symbol: str, timeframe: str, limit: int) -> Optional[List[list]]:
        retries = 3
        for attempt in range(retries):
            try:
                # Busca direta
                return self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            except ccxt.NetworkError as e:
                log.warning(f"Erro rede ({symbol}). Tentativa {attempt+1}. Erro: {e}")
                time.sleep(2)
            except Exception as e:
                log.error(f"Erro candles {symbol}: {e}")
                break
        return None

    def get_current_price(self, symbol: str) -> Optional[float]:
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return float(ticker['last'])
        except Exception as e:
            log.error(f"Erro preço {symbol}: {e}")
            return None