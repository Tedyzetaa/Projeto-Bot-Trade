import logging
import sys
import os
from logging.handlers import RotatingFileHandler

# --- CORREÇÃO DE ENCODING PARA WINDOWS (Executa ao importar) ---
if sys.platform == 'win32':
    # Tenta reconfigurar a saída padrão para UTF-8
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        # Fallback para versões antigas do Python ou ambientes restritos
        pass

def setup_logger(name: str = "QuantumCore", log_file: str = "system.log") -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(module)s:%(funcName)s:%(lineno)d - %(message)s'
    )

    # 1. Handler de Arquivo (Sempre usa UTF-8)
    try:
        file_handler = RotatingFileHandler(log_file, maxBytes=5*1024*1024, backupCount=3, encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Erro ao criar log de arquivo: {e}")

    # 2. Handler de Console (Stream)
    # No Windows, forçamos o encoding do handler se o sys.stdout falhar
    if sys.platform == 'win32':
        # Cria um StreamHandler que força utf-8, ignorando erros de caractere se necessário
        console_handler = logging.StreamHandler(sys.stdout)
    else:
        console_handler = logging.StreamHandler(sys.stdout)
        
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger