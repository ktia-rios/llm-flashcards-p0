"""Preparação da solicitação enviada ao LLM (prompt, corpo e cabeçalhos)."""

from flashcards.config import Config


def montar_prompt(config: Config, transcricao: str) -> str:
    return f"{config.prompt_sistema}\n\nTranscrição da aula:\n{transcricao}"


def montar_payload(config: Config, transcricao: str) -> dict:
    """Corpo da requisição para o endpoint /api/generate do Ollama."""
    return {
        "model": config.modelo,
        "prompt": montar_prompt(config, transcricao),
        "stream": False,
        "options": {
            "temperature": config.temperatura,
            "num_predict": config.max_tokens,
        },
    }


def montar_cabecalhos(config: Config) -> dict:
    """Envia a credencial apenas quando ela estiver configurada."""
    cabecalhos = {"Content-Type": "application/json"}
    if config.api_key:
        cabecalhos["Authorization"] = f"Bearer {config.api_key}"
    return cabecalhos
