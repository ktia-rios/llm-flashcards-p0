"""Captura e validação da transcrição fornecida pelo usuário."""

from flashcards.erros import EntradaInvalida


def ler_entrada(fluxo) -> str:
    """Lê todo o texto do fluxo de entrada (terminal ou arquivo redirecionado)."""
    if fluxo.isatty():
        print("Cole a transcrição da aula e, ao terminar, pressione Enter e depois Ctrl+D:\n")
    return fluxo.read()


def validar_entrada(texto: str) -> str:
    """Remove espaços das pontas e impede o envio de entradas vazias."""
    transcricao = (texto or "").strip()
    if not transcricao:
        raise EntradaInvalida(
            "Nenhuma transcrição foi fornecida. Cole o texto da aula ou use: python3 main.py < arquivo.txt"
        )
    return transcricao
