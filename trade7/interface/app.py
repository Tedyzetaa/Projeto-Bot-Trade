import os
import sys
# --- CORREÇÃO DE ERRO DE DPI (QT/MATPLOTLIB) ---
os.environ["QT_API"] = "pyqt5" 
os.environ["QT_SCALE_FACTOR"] = "1"

import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
import mplfinance as mpf
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import queue
import threading
import asyncio
from datetime import datetime
from core.reporter import TradeReporter

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

class TradingDashboard(ctk.CTk):
    def __init__(self, engine_class, config_obj):
        super().__init__()
        
        self.title("QuantumCore v47.0 - Elite Terminal")
        self.geometry("1500x950")
        
        self.config = config_obj
        self.ui_queue = queue.Queue()
        self.engine = engine_class(config_obj, self.ui_queue)
        self.reporter = TradeReporter()
        self.engine_thread = None
        
        # Controle de Estado da Interface
        self.is_app_running = True  # <--- NOVA FLAG DE CONTROLE
        
        self.selected_symbol = self.config.PAIRS[0]
        self.chart_data_cache = {}
        self.active_trade_lines = {}
        
        # Configuração do Matplotlib
        self.fig, self.ax = plt.subplots(figsize=(8, 5), dpi=100)
        self.fig.patch.set_facecolor('#0e0e0e')
        self.ax.set_facecolor('#0e0e0e')
        
        self.setup_ui()
        
        # Captura o evento de fechar a janela (Botão X)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.after(100, self.check_queue)

    def setup_ui(self):
        self.main_pane = tk.PanedWindow(self, orient=tk.HORIZONTAL, bg="#0a0a0a", sashwidth=6, sashrelief=tk.RAISED)
        self.main_pane.pack(fill="both", expand=True)

        # === SIDEBAR ===
        self.sidebar = ctk.CTkFrame(self.main_pane, corner_radius=0, fg_color="#121212")
        self.main_pane.add(self.sidebar, width=380)

        # Dashboard
        self.fin_frame = ctk.CTkFrame(self.sidebar, fg_color="#1e1e1e", corner_radius=12)
        self.fin_frame.pack(pady=15, padx=15, fill="x")
        self.lbl_cap = ctk.CTkLabel(self.fin_frame, text="Saldo: $0.00", font=("Orbitron", 18, "bold"), text_color="#00ffcc")
        self.lbl_cap.pack(pady=8)
        self.lbl_trades_count = ctk.CTkLabel(self.fin_frame, text="Trades Sessão: 0", font=("Arial", 15, "bold"))
        self.lbl_trades_count.pack(pady=5)

        # Configuração
        self.settings_frame = ctk.CTkFrame(self.sidebar, fg_color="#1e1e1e", corner_radius=12)
        self.settings_frame.pack(pady=10, padx=15, fill="x")

        self.lbl_amount = ctk.CTkLabel(self.settings_frame, text="Valor por Trade ($):")
        self.lbl_amount.pack(pady=(5, 0))
        self.entry_amount = ctk.CTkEntry(self.settings_frame)
        self.entry_amount.pack(pady=5)
        self.entry_amount.insert(0, str(self.config.TRADE_AMOUNT_USDT))

        self.lbl_slots = ctk.CTkLabel(self.settings_frame, text="Max Slots:")
        self.lbl_slots.pack(pady=(5, 0))
        self.entry_slots = ctk.CTkEntry(self.settings_frame)
        self.entry_slots.pack(pady=5)
        self.entry_slots.insert(0, str(self.config.MAX_CONCURRENT_TRADES))

        # Controles
        btn_f = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        btn_f.pack(fill="x", padx=15, pady=10)
        self.btn_start = ctk.CTkButton(btn_f, text="▶ START", fg_color="#27ae60", width=110, command=self.toggle_bot)
        self.btn_start.pack(side="left", padx=5, expand=True)
        
        self.btn_report = ctk.CTkButton(self.sidebar, text="📊 RELATÓRIO", fg_color="#2980b9", command=self.show_report)
        self.btn_report.pack(fill="x", padx=15, pady=(0, 15))

        # Tabela
        ctk.CTkLabel(self.sidebar, text="MERCADO ATIVO", font=("Arial", 11, "bold"), text_color="gray").pack()
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2b2b2b", fieldbackground="#2b2b2b", foreground="white")
        style.map("Treeview", background=[('selected', '#00ffcc')])
        
        self.tree = ttk.Treeview(self.sidebar, columns=("P", "Pr"), show="headings", height=10)
        self.tree.heading("P", text="PAR"); self.tree.column("P", width=100, anchor="center")
        self.tree.heading("Pr", text="PREÇO"); self.tree.column("Pr", width=100, anchor="center")
        self.tree.pack(pady=5, padx=10, fill="x")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # Log
        ctk.CTkLabel(self.sidebar, text="LOG DE OPERAÇÕES", font=("Arial", 11, "bold"), text_color="gray").pack(pady=(15,0))
        self.log_box = ctk.CTkTextbox(self.sidebar, fg_color="#0e0e0e", text_color="#00ff88", font=("Consolas", 10), height=150)
        self.log_box.pack(pady=5, padx=10, fill="both")

        # === ÁREA DIREITA ===
        self.right_pane = tk.PanedWindow(self.main_pane, orient=tk.VERTICAL, bg="#0a0a0a", sashwidth=6)
        self.main_pane.add(self.right_pane)

        self.chart_container = ctk.CTkFrame(self.right_pane, fg_color="#0e0e0e", corner_radius=0)
        self.right_pane.add(self.chart_container)
        
        self.lbl_chart_title = ctk.CTkLabel(self.chart_container, text=f"GRÁFICO: {self.selected_symbol}", font=("Arial", 16, "bold"))
        self.lbl_chart_title.pack(pady=5)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.chart_container)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=15)

    def show_report(self):
        stats = self.reporter.get_summary()
        top = ctk.CTkToplevel(self)
        top.title("Relatório")
        top.geometry("400x300")
        top.attributes("-topmost", True)
        
        ctk.CTkLabel(top, text="📈 PERFORMANCE", font=("Arial", 20, "bold")).pack(pady=20)
        grid = ctk.CTkFrame(top, fg_color="transparent")
        grid.pack(pady=10)
        
        self._add_stat(grid, "Total de Trades:", str(stats['total_trades']), 0, 0)
        self._add_stat(grid, "Taxa de Acerto:", f"{stats['win_rate']:.1f}%", 1, 0, "#2ecc71" if stats['win_rate']>50 else "#e74c3c")
        self._add_stat(grid, "Lucro Total:", f"${stats['total_pnl']:.2f}", 2, 0, "#2ecc71" if stats['total_pnl']>=0 else "#e74c3c")
        self._add_stat(grid, "Melhor Trade:", f"${stats['best_trade']:.2f}", 3, 0, "#f1c40f")

    def _add_stat(self, parent, title, value, row, col, color="white"):
        ctk.CTkLabel(parent, text=title, text_color="#aaa").grid(row=row, column=col, padx=10, pady=5, sticky="e")
        ctk.CTkLabel(parent, text=value, text_color=color, font=("Arial", 14, "bold")).grid(row=row, column=col+1, padx=10, pady=5, sticky="w")

    def check_queue(self):
        # --- TRAVA DE SEGURANÇA ---
        if not self.is_app_running: return # Para o loop se estiver fechando

        try:
            while not self.ui_queue.empty():
                mtype, data = self.ui_queue.get_nowait()
                self.process_data(mtype, data)
        except: pass
        
        # Só reagenda se a app ainda estiver rodando
        if self.is_app_running:
            self.after(100, self.check_queue)

    def process_data(self, mtype, data):
        if mtype == "balance": self.lbl_cap.configure(text=f"Saldo: ${data:.2f}")
        elif mtype == "total_trades": self.lbl_trades_count.configure(text=f"Trades Sessão: {data}")
        elif mtype == "market_update":
            for item in data: self.update_tree_item(item['symbol'], item['price'])
        elif mtype == "chart_data":
            self.chart_data_cache[data['symbol']] = data
            if data['symbol'] == self.selected_symbol: self.render_chart(data)
        elif mtype == "trade_event":
            timestamp = datetime.now().strftime("%H:%M:%S")
            sym = data['symbol']
            if data['type'] == 'BUY':
                msg = f"[{timestamp}] COMPRA {sym} @ ${data['price']}\n"
                self.active_trade_lines[sym] = data['price']
            else:
                msg = f"[{timestamp}] VENDA {sym} ({data.get('reason','')})\n"
                if sym in self.active_trade_lines: del self.active_trade_lines[sym]
            self.log_box.insert("end", msg); self.log_box.see("end")

    def update_tree_item(self, symbol, price):
        found = False
        for item in self.tree.get_children():
            if self.tree.item(item, 'values')[0] == symbol:
                self.tree.item(item, values=(symbol, f"${price:.6f}"))
                found = True; break
        if not found: self.tree.insert("", "end", values=(symbol, f"${price:.6f}"))

    def on_select(self, event):
        sel = self.tree.selection()
        if sel:
            symbol = self.tree.item(sel[0], "values")[0]
            self.selected_symbol = symbol
            self.lbl_chart_title.configure(text=f"GRÁFICO: {symbol}")
            if symbol in self.chart_data_cache: self.render_chart(self.chart_data_cache[symbol])

    def render_chart(self, data):
        try:
            df = pd.DataFrame(data['candles'], columns=['time', 'open', 'high', 'low', 'close', 'vol'])
            df['time'] = pd.to_datetime(df['time'], unit='ms')
            df.set_index('time', inplace=True)
            df = df.tail(60)
            self.ax.clear()
            mc = mpf.make_marketcolors(up='#00ff88', down='#ff3333', inherit=True)
            s = mpf.make_mpf_style(base_mpl_style='dark_background', marketcolors=mc, facecolor='#0e0e0e', gridcolor='#222')
            apds = []
            if self.selected_symbol in self.active_trade_lines:
                price = self.active_trade_lines[self.selected_symbol]
                apds.append(mpf.make_addplot([price]*len(df), color='#2cc985', width=1.5, linestyle='--'))
            mpf.plot(df, type='candle', ax=self.ax, style=s, addplot=apds, volume=False)
            self.canvas.draw_idle()
        except Exception: pass

    def toggle_bot(self):
        if not self.engine.is_running:
            try:
                amt = float(self.entry_amount.get().replace(',', '.'))
                slots = int(self.entry_slots.get())
                self.engine.set_config(amt, slots)
                self.entry_amount.configure(state="disabled")
                self.entry_slots.configure(state="disabled")
                self.engine_thread = threading.Thread(target=self._run_async_engine)
                self.engine_thread.start()
                self.btn_start.configure(text="PARAR", fg_color="#c0392b")
            except ValueError: messagebox.showerror("Erro", "Valores inválidos!")
        else:
            asyncio.run(self.engine.stop())
            self.entry_amount.configure(state="normal")
            self.entry_slots.configure(state="normal")
            self.btn_start.configure(text="▶ START", fg_color="#27ae60")

    def _run_async_engine(self): asyncio.run(self.engine.start())

    def on_closing(self):
        """Fechamento limpo do sistema"""
        print("🛑 Encerrando aplicação...")
        self.is_app_running = False # Para loops da UI
        
        # Para o motor se estiver rodando
        if self.engine.is_running:
            asyncio.run(self.engine.stop())
        
        self.quit()
        self.destroy()
        sys.exit(0)