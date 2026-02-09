import pandas as pd
import numpy as np
from dataclasses import dataclass
from config.settings import TradingConfig

@dataclass
class SignalResult:
    should_buy: bool
    reason: str
    metrics: dict

class SmaStrategy:
    @staticmethod
    def analyze(ohlcv: list, cfg: TradingConfig) -> SignalResult:
        # Precisamos de dados suficientes para o RSI (pelo menos 14 + buffer)
        min_candles = max(cfg.SMA_SLOW, cfg.RSI_PERIOD + 2)
        if not ohlcv or len(ohlcv) < min_candles:
            return SignalResult(False, "Dados insuficientes", {})

        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        # --- 1. CÁLCULO DAS MÉDIAS (SMA) ---
        df['sma_fast'] = df['close'].rolling(window=cfg.SMA_FAST).mean()
        df['sma_slow'] = df['close'].rolling(window=cfg.SMA_SLOW).mean()

        # --- 2. CÁLCULO DO RSI (Wilder's Smoothing) ---
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0))
        loss = (-delta.where(delta < 0, 0))

        # Média Móvel Exponencial (Padrão do Mercado para RSI)
        avg_gain = gain.ewm(com=cfg.RSI_PERIOD - 1, min_periods=cfg.RSI_PERIOD).mean()
        avg_loss = loss.ewm(com=cfg.RSI_PERIOD - 1, min_periods=cfg.RSI_PERIOD).mean()

        rs = avg_gain / avg_loss
        df['rsi'] = 100 - (100 / (1 + rs))

        # Pega valores atuais e anteriores
        last = df.iloc[-2]  # Candle fechado
        prev = df.iloc[-3]  # Candle anterior ao fechado
        
        metrics = {
            'price': last['close'],
            'sma_fast': last['sma_fast'],
            'sma_slow': last['sma_slow'],
            'rsi': last['rsi']  # <--- NOVA MÉTRICA
        }

        # Verifica se os cálculos são válidos (não são NaN)
        if np.isnan(last['sma_fast']) or np.isnan(last['rsi']):
             return SignalResult(False, "Calculando Indicadores...", metrics)

        # --- 3. LÓGICA DE DECISÃO ---
        
        # A. Cruzamento (Golden Cross)
        was_below = prev['sma_fast'] < prev['sma_slow']
        is_above = last['sma_fast'] > last['sma_slow']
        crossover = was_below and is_above

        # B. Filtro de RSI (Evitar Topo)
        # Só compra se o RSI for MENOR que o limite (ex: 70 ou 75)
        rsi_ok = last['rsi'] < cfg.RSI_OVERBOUGHT

        if crossover:
            if rsi_ok:
                return SignalResult(True, f"Cruzamento SMA + RSI {last['rsi']:.1f} (OK)", metrics)
            else:
                # Cruzou, mas o RSI está esticado. Ignora.
                return SignalResult(False, f"Ignorado: RSI Sobrecomprado ({last['rsi']:.1f})", metrics)
        
        return SignalResult(False, "Aguardando", metrics)