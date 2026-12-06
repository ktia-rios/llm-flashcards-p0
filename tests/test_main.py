"""Testes simulados do fluxo completo: o programa encerra de forma controlada, sem rastreamento técnico."""

import io

import main
from flashcards import cliente


def preparar(monkeypatch, env, entrada="O TCP é orientado à conexão."):
    monkeypatch.setattr(main, "load_dotenv", lambda: None)  # ignora o .env real da máquina
    for nome in ["LLM_BASE_URL", "LLM_MODEL", "LLM_TIMEOUT", "LLM_API_KEY", "LLM_REQUIRE_API_KEY",
                 "LLM_TEMPERATURE", "LLM_MAX_TOKENS", "LLM_PROMPT_ARQUIVO"]:
        monkeypatch.delenv(nome, raising=False)
    for nome, valor in env.items():
        monkeypatch.setenv(nome, valor)
    monkeypatch.setattr(main.sys, "stdin", io.StringIO(entrada))


ENV_OK = {"LLM_BASE_URL": "http://localhost:11434", "LLM_MODEL": "qwen3:4b"}


def test_fluxo_completo_com_sucesso(monkeypatch, capsys):
    class Resposta:
        status_code, ok = 200, True

        def json(self):
            return {"response": "**Frente** O que é TCP?\n**Verso** Protocolo orientado à conexão."}

    preparar(monkeypatch, ENV_OK)
    monkeypatch.setattr(cliente.requests, "post", lambda *a, **k: Resposta())
    assert main.executar() == 0
    assert "Protocolo orientado à conexão" in capsys.readouterr().out


def test_configuracao_ausente_encerra_com_mensagem(monkeypatch, capsys):
    preparar(monkeypatch, {})
    assert main.executar() == 1
    erro = capsys.readouterr().err
    assert "LLM_BASE_URL não está configurada" in erro
    assert "Traceback" not in erro


def test_credencial_ausente_encerra_com_mensagem(monkeypatch, capsys):
    preparar(monkeypatch, {**ENV_OK, "LLM_REQUIRE_API_KEY": "true"})
    assert main.executar() == 1
    assert "LLM_API_KEY está vazia" in capsys.readouterr().err


def test_entrada_vazia_nao_chama_o_llm(monkeypatch, capsys):
    preparar(monkeypatch, ENV_OK, entrada="   \n")
    chamado = []
    monkeypatch.setattr(cliente.requests, "post", lambda *a, **k: chamado.append(1))
    assert main.executar() == 1
    assert chamado == []
    assert "Nenhuma transcrição" in capsys.readouterr().err
