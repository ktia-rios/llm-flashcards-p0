"""Testes simulados da entrada, da requisição, da chamada e da resposta.

A chamada HTTP é substituída por respostas falsas, então nenhum teste usa o LLM real.
"""

import pytest
import requests

from flashcards import cliente
from flashcards.config import Config
from flashcards.entrada import validar_entrada
from flashcards.erros import (
    CredencialInvalida,
    EntradaInvalida,
    FalhaComunicacao,
    LLMIndisponivel,
    ModeloNaoEncontrado,
    RespostaInvalida,
    TempoEsgotado,
)
from flashcards.requisicao import montar_cabecalhos, montar_payload
from flashcards.resposta import extrair_flashcards

CONFIG = Config(base_url="http://localhost:11434", modelo="qwen3:4b", timeout=5,
                temperatura=0.4, max_tokens=300, prompt_sistema="Crie flashcards.")
CONFIG_COM_CHAVE = Config(base_url="http://localhost:11434", modelo="qwen3:4b", timeout=5, api_key="segredo-123")


class RespostaFalsa:
    def __init__(self, status=200, json_data=None, json_invalido=False):
        self.status_code = status
        self.ok = 200 <= status < 300
        self._json = json_data
        self._json_invalido = json_invalido

    def json(self):
        if self._json_invalido:
            raise ValueError("não é JSON")
        return self._json


def simular_post(monkeypatch, resultado):
    """Substitui requests.post: devolve `resultado` ou o lança, se for uma exceção."""
    chamadas = []

    def post_falso(url, **kwargs):
        chamadas.append({"url": url, **kwargs})
        if isinstance(resultado, Exception):
            raise resultado
        return resultado

    monkeypatch.setattr(cliente.requests, "post", post_falso)
    return chamadas


# --- Entrada ---------------------------------------------------------------

@pytest.mark.parametrize("texto", ["", "   ", "\n\t\n", None])
def test_entrada_vazia_e_bloqueada(texto):
    with pytest.raises(EntradaInvalida):
        validar_entrada(texto)


def test_entrada_valida_remove_espacos():
    assert validar_entrada("  TCP e UDP  \n") == "TCP e UDP"


# --- Preparação da requisição --------------------------------------------

def test_payload_contem_modelo_e_transcricao():
    payload = montar_payload(CONFIG, "O TCP é orientado à conexão.")
    assert payload["model"] == "qwen3:4b"
    assert payload["stream"] is False
    assert payload["prompt"].startswith("Crie flashcards.")
    assert "O TCP é orientado à conexão." in payload["prompt"]
    assert payload["options"] == {"temperature": 0.4, "num_predict": 300}


def test_cabecalho_sem_credencial():
    assert "Authorization" not in montar_cabecalhos(CONFIG)


def test_cabecalho_com_credencial():
    assert montar_cabecalhos(CONFIG_COM_CHAVE)["Authorization"] == "Bearer segredo-123"


# --- Chamada ao modelo -----------------------------------------------------

def test_chamada_com_sucesso(monkeypatch):
    chamadas = simular_post(monkeypatch, RespostaFalsa(200, {"response": "**Frente** ..."}))
    assert cliente.chamar_llm(CONFIG, {"model": "qwen3:4b"}) == {"response": "**Frente** ..."}
    assert chamadas[0]["url"] == "http://localhost:11434/api/generate"
    assert chamadas[0]["timeout"] == 5
    assert "verify" not in chamadas[0]  # verificação HTTPS mantida no padrão (ligada)


@pytest.mark.parametrize("status", [401, 403])
def test_credencial_invalida(monkeypatch, status):
    simular_post(monkeypatch, RespostaFalsa(status))
    with pytest.raises(CredencialInvalida) as erro:
        cliente.chamar_llm(CONFIG_COM_CHAVE, {})
    assert "segredo-123" not in str(erro.value)  # a mensagem não expõe o segredo


def test_servidor_fora_do_ar(monkeypatch):
    simular_post(monkeypatch, requests.exceptions.ConnectionError("recusado"))
    with pytest.raises(LLMIndisponivel):
        cliente.chamar_llm(CONFIG, {})


@pytest.mark.parametrize("status", [502, 503, 504])
def test_servidor_indisponivel(monkeypatch, status):
    simular_post(monkeypatch, RespostaFalsa(status))
    with pytest.raises(LLMIndisponivel):
        cliente.chamar_llm(CONFIG, {})


def test_timeout(monkeypatch):
    simular_post(monkeypatch, requests.exceptions.ReadTimeout("lento"))
    with pytest.raises(TempoEsgotado):
        cliente.chamar_llm(CONFIG, {})


def test_modelo_inexistente(monkeypatch):
    simular_post(monkeypatch, RespostaFalsa(404))
    with pytest.raises(ModeloNaoEncontrado, match="ollama pull qwen3:4b"):
        cliente.chamar_llm(CONFIG, {})


def test_certificado_https_invalido(monkeypatch):
    simular_post(monkeypatch, requests.exceptions.SSLError("certificado inválido"))
    with pytest.raises(FalhaComunicacao, match="certificado HTTPS"):
        cliente.chamar_llm(CONFIG, {})


def test_falha_de_comunicacao_generica(monkeypatch):
    simular_post(monkeypatch, requests.exceptions.ChunkedEncodingError("conexão interrompida"))
    with pytest.raises(FalhaComunicacao, match="ChunkedEncodingError"):
        cliente.chamar_llm(CONFIG, {})


def test_erro_http_inesperado(monkeypatch):
    simular_post(monkeypatch, RespostaFalsa(500))
    with pytest.raises(FalhaComunicacao, match="500"):
        cliente.chamar_llm(CONFIG, {})


def test_resposta_que_nao_e_json(monkeypatch):
    simular_post(monkeypatch, RespostaFalsa(200, json_invalido=True))
    with pytest.raises(RespostaInvalida):
        cliente.chamar_llm(CONFIG, {})


# --- Tratamento da resposta ----------------------------------------------

def test_extrai_texto_e_remove_think():
    dados = {"response": "<think>raciocínio interno</think>\n**Frente** O que é TCP?"}
    assert extrair_flashcards(dados) == "**Frente** O que é TCP?"


@pytest.mark.parametrize("dados", [{"response": ""}, {"response": "  "}, {"response": "<think>só isso</think>"}])
def test_resposta_vazia(dados):
    with pytest.raises(RespostaInvalida, match="vazia"):
        extrair_flashcards(dados)


@pytest.mark.parametrize("dados", [{}, {"erro": "x"}, {"response": 42}, ["lista"], None])
def test_resposta_em_formato_inesperado(dados):
    with pytest.raises(RespostaInvalida, match="formato inesperado"):
        extrair_flashcards(dados)
