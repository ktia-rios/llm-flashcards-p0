"""Chamada HTTP ao LLM e tradução das falhas para erros compreensíveis."""

import requests

from flashcards.config import Config
from flashcards.erros import (
    CredencialInvalida,
    FalhaComunicacao,
    LLMIndisponivel,
    ModeloNaoEncontrado,
    RespostaInvalida,
    TempoEsgotado,
)
from flashcards.requisicao import montar_cabecalhos


def chamar_llm(config: Config, payload: dict) -> dict:
    """Envia o payload ao endpoint /api/generate e devolve o JSON da resposta."""
    endpoint = f"{config.base_url}/api/generate"
    try:
        # A verificação do certificado HTTPS fica ligada (padrão do requests).
        resposta = requests.post(endpoint, json=payload, headers=montar_cabecalhos(config), timeout=config.timeout)
    except requests.exceptions.SSLError:
        # Precisa vir antes de ConnectionError, que é a classe-mãe de SSLError.
        raise FalhaComunicacao(
            f"Não foi possível validar o certificado HTTPS de {config.base_url}. "
            "Confira se o endereço está correto. A verificação de segurança não é desligada pelo programa."
        )
    except requests.exceptions.ConnectionError:
        raise LLMIndisponivel(
            f"Não foi possível conectar à LLM em {config.base_url}.\n"
            "- Ollama local: confira se ele está rodando (comando: ollama list).\n"
            "- Container da Devel: a LLM leva 1 a 2 minutos para iniciar. Aguarde e tente de novo."
        )
    except requests.exceptions.Timeout:
        raise TempoEsgotado(
            f"A LLM não respondeu em {config.timeout} segundos. "
            "Tente um texto menor, um modelo menor ou aumente LLM_TIMEOUT no arquivo .env."
        )
    except requests.exceptions.RequestException as erro:
        raise FalhaComunicacao(f"Falha de comunicação com a LLM ({type(erro).__name__}). Tente novamente.")

    status = resposta.status_code
    if status in (401, 403):
        raise CredencialInvalida(
            f"O servidor recusou a credencial (HTTP {status}). Confira o valor de LLM_API_KEY no arquivo .env."
        )
    if status == 404:
        raise ModeloNaoEncontrado(
            f"O modelo '{config.modelo}' não foi encontrado no servidor. "
            f"No Ollama local, baixe-o com: ollama pull {config.modelo}"
        )
    if status in (502, 503, 504):
        raise LLMIndisponivel(f"O servidor da LLM está indisponível no momento (HTTP {status}). Tente mais tarde.")
    if not resposta.ok:
        raise FalhaComunicacao(f"O servidor da LLM respondeu com erro HTTP {status}.")

    try:
        return resposta.json()
    except ValueError:
        raise RespostaInvalida("O servidor respondeu em um formato inesperado (não é JSON).")
