# strategy.py

import numpy as np
import pandas as pd
from ta.momentum import RSIIndicator # Biblioteca 'ta' para indicadores técnicos
import config

class TradingStrategy:
    def __init__(self):
        self.rsi_period = config.RSI_PERIOD
        self.rsi_overbought = config.RSI_OVERBOUGHT
        self.rsi_oversold = config.RSI_OVERSOLD
        print(f"Estratégia RSI inicializada: Período={self.rsi_period}, Sobrecompra={self.rsi_overbought}, Sobrevenda={self.rsi_oversold}")

    def calculate_rsi(self, prices):
        """Calcula o RSI a partir de uma lista de preços."""
        if len(prices) < self.rsi_period:
            return None # Não há dados suficientes para calcular o RSI

        # Cria um DataFrame do pandas para usar a biblioteca 'ta'
        df = pd.DataFrame({'close': prices})
        rsi_indicator = RSIIndicator(close=df['close'], window=self.rsi_period)
        rsi = rsi_indicator.rsi().iloc[-1] # Pega o último valor do RSI
        return rsi

    def generate_signal(self, current_rsi, current_price):
        """Gera um sinal de compra, venda ou nenhum."""
        if current_rsi is None:
            print("RSI não calculado (dados insuficientes).")
            return "HOLD" # Manter posição

        print(f"Preço atual: {current_price}, RSI atual: {current_rsi:.2f}")

        if current_rsi < self.rsi_oversold:
            print(f"Sinal: COMPRA (RSI {current_rsi:.2f} < {self.rsi_oversold})")
            return "BUY"
        elif current_rsi > self.rsi_overbought:
            print(f"Sinal: VENDA (RSI {current_rsi:.2f} > {self.rsi_overbought})")
            return "SELL"
        else:
            print(f"Sinal: MANTER (RSI {current_rsi:.2f} entre {self.rsi_oversold} e {self.rsi_overbought})")
            return "HOLD"

# Instalar a biblioteca 'ta'
# pip install ta