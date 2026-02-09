import asyncio
import queue
import time
from typing import Dict
from config.settings import TradingConfig
from infrastructure.exchange import BinanceAdapter
from core.strategy import SmaStrategy
from core.risk_manager import RiskManager
from core.reporter import TradeReporter
from utils.logger import setup_logger

log = setup_logger()

class TradingEngine:
    def __init__(self, config: TradingConfig, ui_queue: queue.Queue = None):
        self.cfg = config
        self.ui_queue = ui_queue
        self.exchange = BinanceAdapter(config.API_KEY, config.SECRET_KEY, config.SANDBOX_MODE)
        self.risk = RiskManager(config)
        self.reporter = TradeReporter() # Usará o novo nome de arquivo definido no reporter
        
        self.active_trades: Dict[str, dict] = {} 
        self.cooldowns: Dict[str, float] = {}
        
        self.is_running = False
        self.total_trades_count = 0

    def set_config(self, trade_amount: float, max_slots: int):
        self.cfg.TRADE_AMOUNT_USDT = trade_amount
        self.cfg.MAX_CONCURRENT_TRADES = max_slots

    async def start(self):
        self.is_running = True
        log.info(f"🔥 Engine Iniciada. Sandbox: {self.cfg.SANDBOX_MODE}")
        self._emit_ui("status", "running")
        
        while self.is_running:
            await asyncio.to_thread(self._cycle_sync)
            await asyncio.sleep(2)

    async def stop(self):
        log.info("🛑 Parando engine...")
        self.is_running = False
        self._emit_ui("status", "stopped")

    def _emit_ui(self, type_: str, data: any):
        if self.ui_queue: self.ui_queue.put((type_, data))

    def _cycle_sync(self):
        balance = self.exchange.fetch_balance()
        self._emit_ui("balance", balance)
        self._emit_ui("active_trades", len(self.active_trades))
        self._emit_ui("total_trades", self.total_trades_count)

        for symbol in list(self.active_trades.keys()):
            self._monitor_exit(symbol)

        market_data = []
        for symbol in self.cfg.PAIRS:
            price = self.exchange.get_current_price(symbol)
            if price:
                market_data.append({"symbol": symbol, "price": price})
                if symbol not in self.active_trades:
                    self._analyze_pair(symbol, balance, price)
        
        self._emit_ui("market_update", market_data)

    def _analyze_pair(self, symbol: str, balance: float, current_price: float):
        if symbol in self.cooldowns:
            if (self.cooldowns[symbol] - time.time()) > 0: return 
            del self.cooldowns[symbol]

        candles = self.exchange.fetch_candles(symbol, self.cfg.TIMEFRAME, self.cfg.LIMIT_CANDLES)
        if not candles: return

        signal = SmaStrategy.analyze(candles, self.cfg)
        self._emit_ui("chart_data", {"symbol": symbol, "candles": candles, "signal": signal})

        if not self.risk.can_open_trade(balance, len(self.active_trades)): return

        if signal.should_buy:
            self._execute_entry(symbol, signal)

    def _execute_entry(self, symbol: str, signal):
        price = signal.metrics['price']
        sl_price = price * (1 - self.cfg.STOP_LOSS_PCT)
        quantity = self.cfg.TRADE_AMOUNT_USDT / price

        # --- ARMAZENA DADOS RICOS PARA O RELATÓRIO ---
        self.active_trades[symbol] = {
            'entry_price': price,
            'quantity': quantity,
            
            # Controle de Risco/Saída
            'sl': sl_price,
            'is_trailing': False,
            
            # Dados de Performance
            'highest_price': price,
            'lowest_price': price,
            'start_time': time.time(),
            
            # Dados da Estratégia
            'sma_fast': signal.metrics['sma_fast'],
            'sma_slow': signal.metrics['sma_slow'],
            'rsi': signal.metrics['rsi']  # <--- AQUI: Guardamos o RSI da entrada
        }
        self.total_trades_count += 1
        
        rsi_val = signal.metrics['rsi']
        log.info(f"✅ COMPRA: {symbol} a ${price} (RSI: {rsi_val:.1f})")
        self._emit_ui("trade_event", {"symbol": symbol, "type": "BUY", "price": price})

    def _monitor_exit(self, symbol: str):
        trade = self.active_trades[symbol]
        curr_price = self.exchange.get_current_price(symbol)
        if not curr_price: return

        # --- ATUALIZA METRICAS DE DESEMPENHO ---
        if curr_price > trade['highest_price']:
            trade['highest_price'] = curr_price
        if curr_price < trade['lowest_price']:
            trade['lowest_price'] = curr_price
        # ---------------------------------------

        pnl_pct = (curr_price - trade['entry_price']) / trade['entry_price']

        # Lógica Trailing
        if not trade['is_trailing'] and pnl_pct >= self.cfg.TRAILING_ARMING_PCT:
            trade['is_trailing'] = True
            log.info(f"🚀 {symbol} ativou Trailing Mode (Lucro: {pnl_pct*100:.2f}%)")
            self._emit_ui("log", f"🚀 {symbol} ativou Trailing Stop")

        if trade['is_trailing']:
            dynamic_sl = trade['highest_price'] * (1 - self.cfg.TRAILING_OFFSET_PCT)
            if dynamic_sl > trade['sl']: trade['sl'] = dynamic_sl

        # Verificação de Saída
        exit_reason = None
        if curr_price <= trade['sl']:
            exit_reason = "TRAILING_STOP" if trade['is_trailing'] else "STOP_LOSS"

        if exit_reason:
            log.info(f"💰 VENDA {symbol}: {exit_reason}")
            
            # Prepara dados finais
            trade_data = trade.copy()
            trade_data['symbol'] = symbol
            trade_data['exit_price'] = curr_price
            trade_data['reason'] = exit_reason
            trade_data['duration'] = time.time() - trade['start_time']
            
            # Salva no CSV Detalhado
            self.reporter.save_trade(trade_data)

            del self.active_trades[symbol]
            self.cooldowns[symbol] = time.time() + 300
            
            self._emit_ui("trade_event", {"symbol": symbol, "type": "SELL", "price": curr_price, "reason": exit_reason})