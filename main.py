import os
import re
import sys

import requests
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env (se existir)
load_dotenv()

# Configurações do servidor LLM, lidas do .env.
# Os valores padrão apontam para o servidor institucional da Devel.
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://llm-internal.softex:9001")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen3.5:9b-q4_K_M")
# Tempo máximo de espera pela resposta, em segundos.
# Modelos rodando só na CPU podem levar alguns minutos.
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "300"))

PROMPT_SISTEMA = """
Você é um assistente educacional especializado em criar materiais de estudo.
Sua tarefa é ler a transcrição de uma aula e extrair os conceitos principais,
transformando-os em um conjunto de flashcards no formato Pergunta e Resposta.

Instruções de Formatação:
- Cada flashcard deve ter uma pergunta clara no campo 'Frente' e uma resposta objetiva no campo 'Verso'.
- Mantenha o foco estritamente no conteúdo fornecido na transcrição.
- Formate a saída em Markdown limpo.
"""


def limpar_resposta(texto: str) -> str:
    """Remove o bloco <think>...</think> que alguns modelos (como o Qwen) incluem na resposta."""
    return re.sub(r"<think>.*?</think>", "", texto, flags=re.DOTALL).strip()


def gerar_flashcards(transcricao: str) -> str:
    """Envia a transcrição para a API do Ollama e retorna os flashcards."""
    endpoint = f"{LLM_BASE_URL.rstrip('/')}/api/generate"
    payload = {
        "model": LLM_MODEL,
        "prompt": f"{PROMPT_SISTEMA}\n\nTranscrição da aula:\n{transcricao}",
        "stream": False,
        "options": {
            "temperature": 0.2
        }
    }

    try:
        # A verificação do certificado HTTPS fica ligada (padrão do requests).
        response = requests.post(endpoint, json=payload, timeout=LLM_TIMEOUT)
    except requests.exceptions.ConnectionError:
        print(f"\n[Erro] Não foi possível conectar à LLM em {LLM_BASE_URL}.")
        print("- Se estiver usando o Ollama local, confira se ele está rodando (comando: ollama list).")
        print("- Se estiver no container da Devel, a LLM leva 1 a 2 minutos para iniciar. Aguarde e tente de novo.")
        sys.exit(1)
    except requests.exceptions.Timeout:
        print(f"\n[Erro] A LLM não respondeu em {LLM_TIMEOUT} segundos.")
        print("Tente um texto menor, um modelo menor ou aumente LLM_TIMEOUT no arquivo .env.")
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"\n[Erro de comunicação com a LLM ({LLM_BASE_URL})]: {e}")
        sys.exit(1)

    if response.status_code == 404:
        print(f"\n[Erro] O modelo '{LLM_MODEL}' não foi encontrado no servidor.")
        print(f"Se estiver usando o Ollama local, baixe o modelo com: ollama pull {LLM_MODEL}")
        sys.exit(1)
    if not response.ok:
        print(f"\n[Erro] A LLM respondeu com o código HTTP {response.status_code}: {response.text}")
        sys.exit(1)

    resposta = limpar_resposta(response.json().get("response", ""))
    if not resposta:
        print("\n[Erro] A LLM retornou uma resposta vazia. Tente novamente.")
        sys.exit(1)
    return resposta


def main():
    print("=== Gerador de Flashcards de Estudo (Nível Básico) ===\n")
    print(f"Conectando ao modelo: {LLM_MODEL} em {LLM_BASE_URL}\n")

    # Recebe a transcrição digitada no terminal ou redirecionada de um arquivo
    if sys.stdin.isatty():
        print("Cole a transcrição da aula e, ao terminar, pressione Enter e depois Ctrl+D:\n")
    try:
        transcricao = sys.stdin.read().strip()
    except KeyboardInterrupt:
        print("\nOperação cancelada pelo usuário.")
        sys.exit(0)

    if not transcricao:
        print("Erro: Nenhuma transcrição foi fornecida.")
        sys.exit(1)

    print("Processando transcrição com a LLM... Por favor, aguarde.\n")
    resultado = gerar_flashcards(transcricao)

    print("=== Flashcards Gerados ===\n")
    print(resultado)


if __name__ == "__main__":
    main()
