"""Erros previsíveis da aplicação.

Cada erro carrega uma mensagem compreensível para o usuário final.
As mensagens nunca incluem o valor de credenciais.
"""


class FlashcardsError(Exception):
    """Erro base: tudo o que o programa sabe tratar herda desta classe."""


class EntradaInvalida(FlashcardsError):
    """A transcrição fornecida está vazia ou não pode ser usada."""


class ConfiguracaoInvalida(FlashcardsError):
    """Uma variável de configuração está ausente ou com valor inválido."""


class CredencialAusente(FlashcardsError):
    """O serviço exige credencial, mas nenhuma foi configurada."""


class CredencialInvalida(FlashcardsError):
    """O serviço recusou a credencial enviada (HTTP 401 ou 403)."""


class LLMIndisponivel(FlashcardsError):
    """Não foi possível conectar ao servidor do LLM ou ele está fora do ar."""


class TempoEsgotado(FlashcardsError):
    """O LLM não respondeu dentro do tempo configurado."""


class ModeloNaoEncontrado(FlashcardsError):
    """O modelo configurado não existe no servidor."""


class FalhaComunicacao(FlashcardsError):
    """Erro de comunicação inesperado com o servidor do LLM."""


class RespostaInvalida(FlashcardsError):
    """O LLM respondeu, mas com conteúdo vazio ou em formato inesperado."""
