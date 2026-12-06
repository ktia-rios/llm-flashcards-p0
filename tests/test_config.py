"""Testes simulados do carregamento da configuração e da credencial (sem chamar o LLM)."""

import pytest

from flashcards.config import carregar_config
from flashcards.erros import ConfiguracaoInvalida, CredencialAusente

BASE = {"LLM_BASE_URL": "http://localhost:11434", "LLM_MODEL": "qwen3:4b"}


def test_configuracao_valida():
    config = carregar_config({**BASE, "LLM_TIMEOUT": "60"})
    assert config.base_url == "http://localhost:11434"
    assert config.modelo == "qwen3:4b"
    assert config.timeout == 60
    assert config.api_key is None


def test_timeout_padrao():
    assert carregar_config(BASE).timeout == 300


@pytest.mark.parametrize("ausente", ["LLM_BASE_URL", "LLM_MODEL"])
def test_variavel_obrigatoria_ausente(ausente):
    env = {k: v for k, v in BASE.items() if k != ausente}
    with pytest.raises(ConfiguracaoInvalida, match=ausente):
        carregar_config(env)


@pytest.mark.parametrize("url", ["localhost:11434", "ftp://servidor", "http://"])
def test_url_invalida(url):
    with pytest.raises(ConfiguracaoInvalida, match="LLM_BASE_URL"):
        carregar_config({**BASE, "LLM_BASE_URL": url})


@pytest.mark.parametrize("timeout", ["abc", "0", "-5"])
def test_timeout_invalido(timeout):
    with pytest.raises(ConfiguracaoInvalida, match="LLM_TIMEOUT"):
        carregar_config({**BASE, "LLM_TIMEOUT": timeout})


def test_credencial_ausente_quando_exigida():
    with pytest.raises(CredencialAusente, match="LLM_API_KEY"):
        carregar_config({**BASE, "LLM_REQUIRE_API_KEY": "true", "LLM_API_KEY": ""})


def test_credencial_nao_aparece_na_representacao():
    config = carregar_config({**BASE, "LLM_API_KEY": "segredo-123"})
    assert "segredo-123" not in repr(config)
    assert "segredo-123" not in str(config)
