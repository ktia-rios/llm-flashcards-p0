"""Tratamento do conteúdo devolvido pelo LLM."""

import re

from flashcards.erros import RespostaInvalida


def extrair_flashcards(dados) -> str:
    """Extrai o texto gerado do JSON do Ollama e remove o raciocínio interno (<think>)."""
    if not isinstance(dados, dict) or "response" not in dados:
        raise RespostaInvalida("A LLM respondeu em um formato inesperado (campo 'response' ausente).")
    texto = dados["response"]
    if not isinstance(texto, str):
        raise RespostaInvalida("A LLM respondeu em um formato inesperado (campo 'response' não é texto).")

    texto = re.sub(r"<think>.*?</think>", "", texto, flags=re.DOTALL).strip()
    if not texto:
        raise RespostaInvalida("A LLM retornou uma resposta vazia. Tente novamente.")
    return texto
