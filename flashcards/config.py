"""Carregamento e validação da configuração a partir de variáveis de ambiente."""

from dataclasses import dataclass
from urllib.parse import urlparse

from flashcards.erros import ConfiguracaoInvalida, CredencialAusente

VALORES_VERDADEIROS = {"1", "true", "sim", "yes"}
VALORES_FALSOS = {"", "0", "false", "nao", "não", "no"}


@dataclass(frozen=True)
class Config:
    base_url: str
    modelo: str
    timeout: int
    api_key: str | None = None

    def __repr__(self) -> str:
        # Nunca mostra o valor da credencial, nem em logs ou mensagens de depuração.
        chave = "configurada" if self.api_key else "não configurada"
        return (f"Config(base_url={self.base_url!r}, modelo={self.modelo!r}, "
                f"timeout={self.timeout}, api_key={chave})")


def _obrigatoria(env, nome: str) -> str:
    valor = (env.get(nome) or "").strip()
    if not valor:
        raise ConfiguracaoInvalida(
            f"A variável {nome} não está configurada. "
            "Copie o arquivo .env.example para .env e preencha os valores (veja o README)."
        )
    return valor


def _inteiro_positivo(env, nome: str, padrao: int) -> int:
    bruto = (env.get(nome) or "").strip()
    if not bruto:
        return padrao
    try:
        valor = int(bruto)
    except ValueError:
        raise ConfiguracaoInvalida(f"A variável {nome} deve ser um número inteiro de segundos (valor atual: {bruto!r}).")
    if valor <= 0:
        raise ConfiguracaoInvalida(f"A variável {nome} deve ser maior que zero (valor atual: {valor}).")
    return valor


def _booleano(env, nome: str) -> bool:
    bruto = (env.get(nome) or "").strip().lower()
    if bruto in VALORES_VERDADEIROS:
        return True
    if bruto in VALORES_FALSOS:
        return False
    raise ConfiguracaoInvalida(f"A variável {nome} deve ser true ou false (valor atual: {bruto!r}).")


def carregar_config(env) -> Config:
    """Lê a configuração de um dicionário de variáveis de ambiente (por exemplo, os.environ)."""
    base_url = _obrigatoria(env, "LLM_BASE_URL")
    url = urlparse(base_url)
    if url.scheme not in ("http", "https") or not url.netloc:
        raise ConfiguracaoInvalida(
            f"LLM_BASE_URL deve ser um endereço começando com http:// ou https:// (valor atual: {base_url!r})."
        )

    modelo = _obrigatoria(env, "LLM_MODEL")
    timeout = _inteiro_positivo(env, "LLM_TIMEOUT", padrao=300)

    api_key = (env.get("LLM_API_KEY") or "").strip() or None
    if _booleano(env, "LLM_REQUIRE_API_KEY") and api_key is None:
        raise CredencialAusente(
            "O servidor configurado exige uma credencial, mas LLM_API_KEY está vazia. "
            "Preencha LLM_API_KEY no arquivo .env."
        )

    return Config(base_url=base_url.rstrip("/"), modelo=modelo, timeout=timeout, api_key=api_key)
