"""Registros (logs) simples da execução.

O que É registrado: horário, etapa, modelo, servidor (só protocolo, host e porta),
tamanho da entrada e da saída em caracteres, código HTTP, duração e tipo de erro.

O que NUNCA é registrado: a transcrição, os flashcards gerados, o prompt,
credenciais ou qualquer dado pessoal.
"""

import logging
import sys
from pathlib import Path
from urllib.parse import urlparse

from flashcards.config import RAIZ_PROJETO

LOGGER = logging.getLogger("flashcards")
ARQUIVO_PADRAO = "logs/execucao.log"
NIVEIS = {"DEBUG", "INFO", "WARNING", "ERROR"}


def configurar_registro(env) -> Path | None:
    """Envia os registros para um arquivo. Se não for possível, a aplicação segue sem registros."""
    for handler in list(LOGGER.handlers):
        LOGGER.removeHandler(handler)
        handler.close()
    LOGGER.propagate = False  # não mistura os registros com a saída do terminal

    nivel = (env.get("LOG_NIVEL") or "INFO").strip().upper()
    LOGGER.setLevel(nivel if nivel in NIVEIS else "INFO")

    caminho = Path((env.get("LOG_ARQUIVO") or "").strip() or ARQUIVO_PADRAO)
    if not caminho.is_absolute():
        caminho = RAIZ_PROJETO / caminho
    try:
        caminho.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(caminho, encoding="utf-8")
    except OSError:
        print(f"[Aviso] Não foi possível gravar registros em {caminho}. Seguindo sem registros.", file=sys.stderr)
        LOGGER.addHandler(logging.NullHandler())
        return None
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    LOGGER.addHandler(handler)
    return caminho


def servidor_seguro(url: str) -> str:
    """Reduz a URL a protocolo, host e porta, descartando usuário, senha, caminho e parâmetros."""
    partes = urlparse(url)
    porta = f":{partes.port}" if partes.port else ""
    return f"{partes.scheme}://{partes.hostname}{porta}"
