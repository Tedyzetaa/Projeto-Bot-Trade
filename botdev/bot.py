# bot.py

import time
import config
from binance_client import binance_api
from strategy import TradingStrategy

class TradingBot:
    def __init__(self):
        self.strategy = TradingStrategy()
        self.symbol = config.SYMBOL
        self.interval = config.INTERVAL
        self.trade_quantity = config.TRADE_QUANTITY
        self.check_interval_seconds = config.CHECK_INTERVAL_SECONDS
        print(f"Bot inicializado para o par: {self.symbol}, intervalo: {self.interval}")
        print(f"Quantidade de trade: {self.trade_quantity}")

    def run(self):
        """Loop principal de execução do bot."""
        print("Iniciando o bot de trading...")
        while True:
            try:
                # 1. Obter dados de mercado
                prices = binance_api.get_klines(self.symbol, self.interval, limit=config.RSI_PERIOD + 5) # Pegar dados suficientes para o RSI
                if prices is None or len(prices) < config.RSI_PERIOD:
                    print(f"Não há dados suficientes para calcular o RSI. Necessário {config.RSI_PERIOD} velas, obtido {len(prices) if prices else 0}.")
                    time.sleep(self.check_interval_seconds)
                    continue

                current_price = prices[-1] # Último preço de fechamento
                
                # 2. Calcular indicador (RSI)
                current_rsi = self.strategy.calculate_rsi(prices)

                # 3. Gerar sinal de trade
                signal = self.strategy.generate_signal(current_rsi, current_price)

                # 4. Executar trade com base no sinal
                if signal == "BUY":
                    # Verificar se tem saldo para comprar
                    usdt_balance = binance_api.get_asset_balance('USDT')
                    cost_of_trade = self.trade_quantity * current_price
                    if usdt_balance >= cost_of_trade:
                        binance_api.create_market_order(self.symbol, 'BUY', self.trade_quantity)
                    else:
                        print(f"Saldo insuficiente de USDT para comprar {self.trade_quantity} {self.symbol}. Necessário: {cost_of_trade:.2f} USDT, Disponível: {usdt_balance:.2f} USDT.")
                elif signal == "SELL":
                    # Verificar se tem saldo da cripto para vender
                    crypto_balance = binance_api.get_asset_balance(self.symbol.replace('USDT', '')) # Ex: BTC para BTCUSDT
                    if crypto_balance >= self.trade_quantity:
                        binance_api.create_market_order(self.symbol, 'SELL', self.trade_quantity)
                    else:
                        print(f"Saldo insuficiente de {self.symbol.replace('USDT', '')} para vender {self.trade_quantity}. Disponível: {crypto_balance:.5f}.")
                else:
                    print("Nenhum sinal de trade gerado, mantendo a posição.")

            except Exception as e:
                print(f"Ocorreu um erro no loop principal do bot: {e}")
                # Em um bot real, você pode querer implementar um sistema de logs mais robusto
                # e talvez um mecanismo para reiniciar ou alertar.

            # Espera antes da próxima verificação
            print(f"Aguardando {self.check_interval_seconds} segundos para a próxima verificação...")
            time.sleep(self.check_interval_seconds)

if __name__ == "__main__":
    bot = TradingBot()
    bot.run()