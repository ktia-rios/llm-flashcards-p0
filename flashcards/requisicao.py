"""Preparação da solicitação enviada ao LLM (prompt, corpo e cabeçalhos)."""

from flashcards.config import Config

PROMPT_SISTEMA = """
Você é um assistente educacional especializado em criar materiais de estudo.
Sua tarefa é ler a transcrição de uma aula e extrair os conceitos principais,
transformando-os em um conjunto de flashcards no formato Pergunta e Resposta.

Instruções de Formatação:
- Cada flashcard deve ter uma pergunta clara no campo 'Frente' e uma resposta objetiva no campo 'Verso'.
- Mantenha o foco estritamente no conteúdo fornecido na transcrição.
- Formate a saída em Markdown limpo.
""".strip()


def montar_prompt(transcricao: str) -> str:
    return f"{PROMPT_SISTEMA}\n\nTranscrição da aula:\n{transcricao}"


def montar_payload(config: Config, transcricao: str) -> dict:
    """Corpo da requisição para o endpoint /api/generate do Ollama."""
    return {
        "model": config.modelo,
        "prompt": montar_prompt(transcricao),
        "stream": False,
        "options": {"temperature": 0.2},
    }


def montar_cabecalhos(config: Config) -> dict:
    """Envia a credencial apenas quando ela estiver configurada."""
    cabecalhos = {"Content-Type": "application/json"}
    if config.api_key:
        cabecalhos["Authorization"] = f"Bearer {config.api_key}"
    return cabecalhos
