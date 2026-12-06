"""Ponto de entrada: coordena as etapas, sem implementar nenhuma delas."""

import os
import sys

from dotenv import load_dotenv

from flashcards.cliente import chamar_llm
from flashcards.config import carregar_config
from flashcards.entrada import ler_entrada, validar_entrada
from flashcards.erros import FlashcardsError
from flashcards.registro import LOGGER, configurar_registro, servidor_seguro
from flashcards.requisicao import montar_payload
from flashcards.resposta import extrair_flashcards
from flashcards.saida import apresentar_cabecalho, apresentar_erro, apresentar_flashcards


def executar() -> int:
    load_dotenv()
    configurar_registro(os.environ)
    LOGGER.info("execucao inicio")
    try:
        config = carregar_config(os.environ)
        LOGGER.info("config ok servidor=%s modelo=%s temperatura=%s max_tokens=%s credencial=%s",
                    servidor_seguro(config.base_url), config.modelo, config.temperatura,
                    config.max_tokens, "sim" if config.api_key else "nao")
        apresentar_cabecalho(config)
        transcricao = validar_entrada(ler_entrada(sys.stdin))
        LOGGER.info("entrada ok caracteres=%d", len(transcricao))
        print("Processando transcrição com a LLM... Por favor, aguarde.\n")
        dados = chamar_llm(config, montar_payload(config, transcricao))
        flashcards = extrair_flashcards(dados)
        LOGGER.info("resposta ok caracteres=%d", len(flashcards))
        apresentar_flashcards(flashcards)
        LOGGER.info("execucao fim status=sucesso")
        return 0
    except FlashcardsError as erro:
        LOGGER.error("execucao fim status=erro tipo=%s", type(erro).__name__)
        apresentar_erro(str(erro))
        return 1
    except KeyboardInterrupt:
        LOGGER.warning("execucao fim status=cancelada")
        apresentar_erro("Operação cancelada pelo usuário.")
        return 130


if __name__ == "__main__":
    sys.exit(executar())
