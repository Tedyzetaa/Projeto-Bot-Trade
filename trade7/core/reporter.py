import csv
import os
import pandas as pd
from datetime import datetime

class TradeReporter:
    def __init__(self, filename="relatorio_trades_detalhado.csv"):
        self.filename = filename
        self._init_file()

    def _init_file(self):
        if not os.path.exists(self.filename):
            with open(self.filename, mode='w', newline='') as f:
                writer = csv.writer(f)
                header = [
                    "DATA_ENTRADA", "DATA_SAIDA", "PAR", "TIPO", 
                    "PRECO_ENTRADA", "PRECO_SAIDA", "QTD",
                    "SMA_FAST_ENTRADA", "SMA_SLOW_ENTRADA", 
                    "RSI_ENTRADA", # <--- NOVA COLUNA
                    "LUCRO_%", "LUCRO_$", 
                    "MAX_RUNUP_%", "MAX_DRAWDOWN_%", 
                    "DURACAO_SEG", "MOTIVO_SAIDA"
                ]
                writer.writerow(header)

    def save_trade(self, trade_data):
        entry = trade_data['entry_price']
        exit_p = trade_data['exit_price']
        quantity = trade_data['quantity']
        
        pnl_pct = (exit_p - entry) / entry
        pnl_usd = (exit_p - entry) * quantity
        
        tipo = "WIN" if pnl_usd > 0 else "LOSS"
        
        fmt = "%Y-%m-%d %H:%M:%S"
        t_start = datetime.fromtimestamp(trade_data['start_time']).strftime(fmt)
        t_end = datetime.now().strftime(fmt)
        
        drawdown = (trade_data['lowest_price'] - entry) / entry
        runup = (trade_data['highest_price'] - entry) / entry

        with open(self.filename, mode='a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                t_start,
                t_end,
                trade_data['symbol'],
                tipo,
                f"{entry:.8f}",
                f"{exit_p:.8f}",
                f"{quantity:.2f}",
                f"{trade_data['sma_fast']:.8f}", 
                f"{trade_data['sma_slow']:.8f}", 
                f"{trade_data.get('rsi', 0):.2f}", # <--- SALVA O RSI
                f"{pnl_pct*100:.2f}%",
                f"{pnl_usd:.2f}",
                f"{runup*100:.2f}%",     
                f"{drawdown*100:.2f}%",  
                f"{int(trade_data['duration'])}s",
                trade_data['reason']
            ])

    def get_summary(self):
        if not os.path.exists(self.filename):
            return {"total_trades": 0, "win_rate": 0, "total_pnl": 0.0, "best_trade": 0.0}
        try:
            df = pd.read_csv(self.filename)
            if df.empty: return {"total_trades": 0, "win_rate": 0, "total_pnl": 0.0, "best_trade": 0.0}
            df['LUCRO_$'] = pd.to_numeric(df['LUCRO_$'], errors='coerce')
            total_trades = len(df)
            wins = len(df[df['LUCRO_$'] > 0])
            win_rate = (wins / total_trades) * 100
            total_pnl = df['LUCRO_$'].sum()
            best_trade = df['LUCRO_$'].max()
            return {
                "total_trades": total_trades,
                "win_rate": win_rate,
                "total_pnl": total_pnl,
                "best_trade": best_trade
            }
        except: return {"total_trades": 0, "win_rate": 0, "total_pnl": 0.0, "best_trade": 0.0}