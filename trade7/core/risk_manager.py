from decimal import Decimal
from config.settings import TradingConfig

class RiskManager:
    def __init__(self, config: TradingConfig):
        self.cfg = config

    def can_open_trade(self, current_balance: float, active_trades: int) -> bool:
        """Verifica regras básicas de entrada."""
        if active_trades >= self.cfg.MAX_CONCURRENT_TRADES:
            return False
        
        if current_balance < self.cfg.TRADE_AMOUNT_USDT:
            return False
            
        return True

    def calculate_targets(self, entry_price: float):
        """Calcula SL e TP baseado na configuração."""
        price = Decimal(str(entry_price)) # Decimal para precisão financeira
        sl_pct = Decimal(str(self.cfg.STOP_LOSS_PCT))
        tp_pct = Decimal(str(self.cfg.TAKE_PROFIT_PCT))

        return {
            'sl': float(price * (1 - sl_pct)),
            'tp': float(price * (1 + tp_pct))
        }