"""Ponto de entrada: coordena as etapas, sem implementar nenhuma delas."""

import os
import sys

from dotenv import load_dotenv

from flashcards.cliente import chamar_llm
from flashcards.config import carregar_config
from flashcards.entrada import ler_entrada, validar_entrada
from flashcards.erros import FlashcardsError
from flashcards.requisicao import montar_payload
from flashcards.resposta import extrair_flashcards
from flashcards.saida import apresentar_cabecalho, apresentar_erro, apresentar_flashcards


def executar() -> int:
    load_dotenv()
    try:
        config = carregar_config(os.environ)
        apresentar_cabecalho(config)
        transcricao = validar_entrada(ler_entrada(sys.stdin))
        print("Processando transcrição com a LLM... Por favor, aguarde.\n")
        dados = chamar_llm(config, montar_payload(config, transcricao))
        apresentar_flashcards(extrair_flashcards(dados))
        return 0
    except FlashcardsError as erro:
        apresentar_erro(str(erro))
        return 1
    except KeyboardInterrupt:
        apresentar_erro("Operação cancelada pelo usuário.")
        return 130


if __name__ == "__main__":
    sys.exit(executar())
