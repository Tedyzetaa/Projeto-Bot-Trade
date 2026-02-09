# binance_client.py

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
import config

class BinanceAPI:
    def __init__(self, api_key, api_secret):
        try:
            self.client = Client(api_key, api_secret)
            # Testa a conexão fazendo uma requisição leve
            self.client.ping()
            print("Conexão com a API da Binance estabelecida com sucesso.")
        except BinanceAPIException as e:
            print(f"Erro na API da Binance ao conectar: {e}")
            raise
        except BinanceRequestException as e:
            print(f"Erro de requisição da Binance ao conectar: {e}")
            raise
        except Exception as e:
            print(f"Erro inesperado ao conectar à Binance: {e}")
            raise

    def get_klines(self, symbol, interval, limit=500):
        """Obtém dados de velas (candlesticks)."""
        try:
            klines = self.client.get_klines(symbol=symbol, interval=interval, limit=limit)
            # Retorna apenas os preços de fechamento
            return [float(k[4]) for k in klines] # k[4] é o preço de fechamento
        except BinanceAPIException as e:
            print(f"Erro ao obter klines para {symbol}: {e}")
            return None
        except Exception as e:
            print(f"Erro inesperado ao obter klines: {e}")
            return None

    def create_market_order(self, symbol, side, quantity):
        """Cria uma ordem de mercado (compra ou venda)."""
        try:
            print(f"Tentando colocar ordem de {side} {quantity} de {symbol}...")
            order = self.client.create_order(
                symbol=symbol,
                side=side,
                type='MARKET', # Ordem de mercado
                quantity=quantity
            )
            print(f"Ordem de {side} executada com sucesso: {order}")
            return order
        except BinanceAPIException as e:
            print(f"Erro na API da Binance ao criar ordem: {e}")
            # Considerar tratar erros específicos, como saldo insuficiente (code -2010)
            return None
        except Exception as e:
            print(f"Erro inesperado ao criar ordem: {e}")
            return None

    def get_asset_balance(self, asset):
        """Obtém o saldo disponível de um ativo."""
        try:
            balance = self.client.get_asset_balance(asset=asset)
            return float(balance['free'])
        except BinanceAPIException as e:
            print(f"Erro ao obter saldo do ativo {asset}: {e}")
            return 0.0
        except Exception as e:
            print(f"Erro inesperado ao obter saldo: {e}")
            return 0.0

# Inicializa o cliente Binance usando as chaves do config
binance_api = BinanceAPI(config.BINANCE_API_KEY, config.BINANCE_SECRET_KEY)