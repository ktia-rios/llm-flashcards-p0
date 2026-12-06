"""Apresentação do resultado e das mensagens ao usuário."""

import sys


def apresentar_cabecalho(config) -> None:
    print("=== Gerador de Flashcards de Estudo ===\n")
    print(f"Conectando ao modelo: {config.modelo} em {config.base_url}\n")


def apresentar_flashcards(texto: str) -> None:
    print("=== Flashcards Gerados ===\n")
    print(texto)


def apresentar_erro(mensagem: str) -> None:
    print(f"\n[Erro] {mensagem}", file=sys.stderr)
