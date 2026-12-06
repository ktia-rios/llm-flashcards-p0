"""Testes simulados do fluxo completo: o programa encerra de forma controlada, sem rastreamento técnico."""

import io

import main
from flashcards import cliente


def preparar(monkeypatch, env, entrada="O TCP é orientado à conexão.", log=None):
    monkeypatch.setattr(main, "load_dotenv", lambda: None)  # ignora o .env real da máquina
    for nome in ["LLM_BASE_URL", "LLM_MODEL", "LLM_TIMEOUT", "LLM_API_KEY", "LLM_REQUIRE_API_KEY",
                 "LLM_TEMPERATURE", "LLM_MAX_TOKENS", "LLM_PROMPT_ARQUIVO", "LOG_ARQUIVO", "LOG_NIVEL"]:
        monkeypatch.delenv(nome, raising=False)
    for nome, valor in env.items():
        monkeypatch.setenv(nome, valor)
    monkeypatch.setattr(main.sys, "stdin", io.StringIO(entrada))
    if log is not None:
        monkeypatch.setenv("LOG_ARQUIVO", str(log))


ENV_OK = {"LLM_BASE_URL": "http://localhost:11434", "LLM_MODEL": "qwen3:4b"}


def test_fluxo_completo_com_sucesso(monkeypatch, capsys, tmp_path):
    class Resposta:
        status_code, ok = 200, True

        def json(self):
            return {"response": "**Frente** O que é TCP?\n**Verso** Protocolo orientado à conexão."}

    preparar(monkeypatch, ENV_OK, log=tmp_path / "execucao.log")
    monkeypatch.setattr(cliente.requests, "post", lambda *a, **k: Resposta())
    assert main.executar() == 0
    assert "Protocolo orientado à conexão" in capsys.readouterr().out


def test_configuracao_ausente_encerra_com_mensagem(monkeypatch, capsys, tmp_path):
    preparar(monkeypatch, {}, log=tmp_path / "execucao.log")
    assert main.executar() == 1
    erro = capsys.readouterr().err
    assert "LLM_BASE_URL não está configurada" in erro
    assert "Traceback" not in erro


def test_credencial_ausente_encerra_com_mensagem(monkeypatch, capsys, tmp_path):
    preparar(monkeypatch, {**ENV_OK, "LLM_REQUIRE_API_KEY": "true"}, log=tmp_path / "execucao.log")
    assert main.executar() == 1
    assert "LLM_API_KEY está vazia" in capsys.readouterr().err


def test_entrada_vazia_nao_chama_o_llm(monkeypatch, capsys, tmp_path):
    preparar(monkeypatch, ENV_OK, entrada="   \n", log=tmp_path / "execucao.log")
    chamado = []
    monkeypatch.setattr(cliente.requests, "post", lambda *a, **k: chamado.append(1))
    assert main.executar() == 1
    assert chamado == []
    assert "Nenhuma transcrição" in capsys.readouterr().err


# --- Registros (nível Avançado) -------------------------------------------

class RespostaOk:
    status_code, ok = 200, True

    def json(self):
        return {"response": "**Frente** Pergunta secreta gerada\n**Verso** Resposta secreta gerada"}


def test_registro_nao_guarda_conteudo_nem_credencial(monkeypatch, tmp_path):
    log = tmp_path / "execucao.log"
    env = {"LLM_BASE_URL": "https://usuario:senha123@servidor.exemplo:9001/caminho?token=abc",
           "LLM_MODEL": "qwen3:4b", "LLM_API_KEY": "segredo-123"}
    preparar(monkeypatch, env, entrada="Transcrição com dado pessoal: CPF 123.456.789-00", log=log)
    monkeypatch.setattr(cliente.requests, "post", lambda *a, **k: RespostaOk())

    assert main.executar() == 0
    conteudo = log.read_text(encoding="utf-8")

    # registra o que ajuda a entender a execução...
    assert "execucao inicio" in conteudo
    assert "servidor=https://servidor.exemplo:9001" in conteudo
    assert "status=200" in conteudo
    assert "execucao fim status=sucesso" in conteudo
    # ...e nada sensível
    for proibido in ["segredo-123", "senha123", "usuario", "token=abc", "CPF", "123.456.789-00", "secreta"]:
        assert proibido not in conteudo


def test_registro_de_erro_guarda_so_o_tipo(monkeypatch, tmp_path):
    log = tmp_path / "execucao.log"
    preparar(monkeypatch, ENV_OK, entrada="", log=log)
    assert main.executar() == 1
    assert "status=erro tipo=EntradaInvalida" in log.read_text(encoding="utf-8")
