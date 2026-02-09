import sys
import logging
from config.settings import TradingConfig
from core.engine import TradingEngine
from interface.app import TradingDashboard # Importa nossa nova UI
from utils.logger import setup_logger

# Configuração para Windows (UTF-8 e Asyncio)
if sys.platform == 'win32':
    import asyncio
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except: pass

log = setup_logger()

def main():
    # 1. Carrega Configuração
    try:
        config = TradingConfig()
        config.validate()
    except ValueError as e:
        log.critical(str(e))
        sys.exit(1)

    # 2. Inicia a Aplicação Gráfica
    # A UI é dona do Motor agora. Ela o inicia e para.
    app = TradingDashboard(TradingEngine, config)
    
    # Loop de bloqueio do Tkinter (deve ser o principal)
    try:
        app.mainloop()
    except KeyboardInterrupt:
        sys.exit(0)

if __name__ == "__main__":
    main()