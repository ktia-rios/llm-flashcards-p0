# Relatório de Execução — P0 Gerador de Flashcards com LLM

**Repositório:** https://github.com/ktia-rios/llm-flashcards-p0
**Vídeo:** _link a ser adicionado_
**Tags:** `p0-basico`, `p0-intermediario`, `p0-avancado`

---

## 1. Evolução por nível

**Básico (`p0-basico`).** Programa de terminal que lê a transcrição de uma aula, envia ao Ollama pela API REST (`/api/generate`) com `temperature` 0.2 e mostra os flashcards em Markdown. Endereço e modelo ficam no `.env`, e as dependências estão no `requirements.txt`. Também foram corrigidos o `verify=False` (que desligava a verificação HTTPS) e o README incompleto, e foi feito o primeiro teste real com o Ollama local (`qwen3:4b`). Tudo foi integrado pelo pull request #1.

**Intermediário (`p0-intermediario`).** O código foi separado em módulos, um por responsabilidade: entrada, configuração, requisição, chamada, resposta, apresentação e erros. Os erros previsíveis agora têm mensagens compreensíveis: entrada vazia, configuração ausente ou inválida, credencial ausente ou inválida, servidor fora do ar ou indisponível, timeout, modelo inexistente, certificado HTTPS inválido e resposta vazia ou em formato inesperado. Entrou suporte opcional a credencial (`LLM_API_KEY`) e 46 testes simulados com `pytest`. Integrado pelo pull request #2.

**Avançado (`p0-avancado`).** Temperatura, limite de tokens e o arquivo de prompt passaram a ser configuráveis pelo `.env`, sem alterar o código. Entraram registros de execução em `logs/execucao.log`, sem conteúdo sensível. O README ganhou a documentação de versões, limites e limitações. A instalação foi validada em ambiente limpo. Agora são 58 testes simulados.

---

## 2. Decisões principais

| Decisão | Alternativa considerada | Justificativa |
|---|---|---|
| Usar o Ollama local (`qwen3:4b`) para desenvolver e testar | Esperar a plataforma da Devel voltar, ou usar um LLM na nuvem com chave (Gemini, Groq) | A plataforma estava fora do ar. O Ollama local usa a **mesma API** do servidor institucional, então o código não muda, só o `.env`. É gratuito e roda no computador disponível (14 GB de RAM, GPU NVIDIA). O `qwen3:4b` é da mesma família do modelo institucional. |
| Chamar a API REST direto com `requests` | Usar a biblioteca oficial `ollama` para Python | A chamada direta deixa visíveis o endpoint, o corpo, os cabeçalhos e os códigos HTTP, que é o que a competência C03 pede, e permite tratar cada erro de forma específica. |
| Demonstrar credencial ausente e inválida com **testes simulados** | Colocar um proxy com autenticação na frente do Ollama | O Ollama não tem autenticação, e o enunciado permite simulação nesse caso. Um proxy só para o teste aumentaria a complexidade sem benefício para o usuário. |
| Prompt em arquivo (`prompts/flashcards.txt`) e parâmetros no `.env` | Deixar prompt e parâmetros fixos no código | Permite ajustar o comportamento (por exemplo, pedir só 5 flashcards ou mudar a temperatura) sem mexer no núcleo da aplicação. |
| Registros com metadados apenas (tamanhos, status, duração, tipo de erro) | Registrar a transcrição e a resposta completas para depuração | Transcrições podem ter dados pessoais. Os metadados bastam para entender a execução sem guardar conteúdo sensível. |

---

## 3. Testes e resultados

### Testes reais (Ollama local, `qwen3:4b`)

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
|---|---|---|---|
| R1 – Sucesso | `transcricao_exemplo.txt` (camada de transporte, TCP e UDP) | Flashcards corretos e fiéis ao texto | ✅ 4 flashcards corretos, sem informação inventada (saída no README) |
| R2 – Modelo inexistente | `LLM_MODEL=nao-existe` | Mensagem pedindo `ollama pull` | ⏳ _preencher após executar_ |
| R3 – Servidor fora do ar | Ollama parado (`systemctl stop ollama`) | Mensagem "Não foi possível conectar à LLM" | ⏳ _preencher após executar_ |
| R4 – Entrada vazia | `Ctrl+D` sem digitar | Mensagem "Nenhuma transcrição foi fornecida", sem chamar o LLM | ⏳ _preencher após executar_ |

### Testes simulados (`python3 -m pytest -v`, 58 testes, todos passando)

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
|---|---|---|---|
| S1 – Fluxo completo | Resposta HTTP 200 simulada | Flashcards exibidos, código de saída 0 | ✅ Passou |
| S2 – Configuração ausente | Sem `LLM_BASE_URL` | Mensagem indicando a variável, sem rastreamento técnico | ✅ Passou |
| S3 – Configuração inválida | URL sem `http://`, timeout `abc`, temperatura `2.5`, prompt inexistente | Mensagem indicando a variável | ✅ Passou |
| S4 – Credencial ausente | `LLM_REQUIRE_API_KEY=true` sem chave | Mensagem "LLM_API_KEY está vazia" | ✅ Passou |
| S5 – Credencial inválida | Servidor responde 401 / 403 | Mensagem "servidor recusou a credencial", sem mostrar a chave | ✅ Passou |
| S6 – Servidor indisponível | Conexão recusada; HTTP 502/503/504 | Mensagem de indisponibilidade | ✅ Passou |
| S7 – Timeout | `ReadTimeout` simulado | Mensagem sugerindo aumentar `LLM_TIMEOUT` | ✅ Passou |
| S8 – Modelo inexistente | HTTP 404 | Mensagem com `ollama pull` | ✅ Passou |
| S9 – Certificado HTTPS inválido | `SSLError` simulado | Mensagem sobre certificado, sem desligar a verificação | ✅ Passou |
| S10 – Resposta inesperada | Não é JSON; sem `response`; `response` numérico | Mensagem "formato inesperado" | ✅ Passou |
| S11 – Resposta vazia | `""` ou só `<think>...</think>` | Mensagem "resposta vazia" | ✅ Passou |
| S12 – Entrada vazia | Texto só com espaços | Erro antes de chamar o LLM | ✅ Passou |
| S13 – Parâmetros | `LLM_TEMPERATURE=0,7`, `LLM_MAX_TOKENS=500` | Valores enviados em `options` | ✅ Passou |
| S14 – Registros sem dados sensíveis | Chave, senha na URL e CPF na transcrição | Nada disso aparece no log | ✅ Passou |

### Validação em ambiente limpo

| Passo | Resultado |
|---|---|
| Clone novo do GitHub em outra pasta, novo ambiente virtual com **Python 3.10.20** (versão mínima) | ✅ |
| `pip install -r requirements.txt` | ✅ Instalou `requests` 2.34.2, `python-dotenv` 1.2.3 e `pytest` 9.1.1 |
| `cp .env.example .env` e `python -m pytest` | ✅ 58 testes passaram |
| `python main.py < transcricao_exemplo.txt` com servidor simulado | ✅ Flashcards exibidos e log criado em `logs/` |
| Execução sem `.env` | ✅ Mensagem pedindo para copiar o `.env.example` |
| Seguindo o README no computador da autora, com Ollama real | ⏳ _preencher_ |

A validação no ambiente limpo não revelou problemas. Ela foi feita no ambiente em nuvem do assistente de IA, com servidor simulado, porque lá não havia Ollama.

---

## 4. Falhas e limitações

**1. Plataforma institucional indisponível.**
- *O que aconteceu:* a página do laboratório da Devel não carregou, então não foi possível rodar a aplicação no container nem usar o `qwen3.5:9b-q4_K_M`.
- *Como foi identificado:* ao tentar acessar o portal para iniciar o container.
- *Como foi tratado:* desenvolvimento e testes com o Ollama local, que tem a mesma API. A troca de servidor é feita só pelo `.env`, e o caso está documentado no README.
- *Por que permanece:* a recuperação da plataforma depende da equipe técnica. A aplicação continua sem teste com o modelo institucional.

**2. Instalação do Ollama falhou no terminal do VS Code.**
- *O que aconteceu:* o instalador mostrou `This script requires superuser permissions` e, em seguida, `sudo: comando não encontrado`.
- *Como foi identificado:* o `cat /etc/os-release` mostrou "Freedesktop SDK (Flatpak runtime)". O VS Code estava instalado como Flatpak, e o terminal dele roda isolado do sistema.
- *Como foi tratado:* o Ollama foi instalado pelo terminal do sistema. O programa Python continua rodando no VS Code e acessa o Ollama por `localhost`. A solução está documentada nas "Limitações conhecidas" do README.

**3. Erro de certificado HTTPS aparecia como "servidor fora do ar".**
- *O que aconteceu:* na biblioteca `requests`, `SSLError` é uma subclasse de `ConnectionError`, então um certificado inválido gerava a mensagem errada.
- *Como foi identificado:* um teste simulado de falha de comunicação falhou no nível Intermediário.
- *Como foi tratado:* foi criado um tratamento específico para `SSLError`, antes do de `ConnectionError`, com uma mensagem própria e um teste que cobre o caso.

**4. Limite de tokens e modelos que "pensam".**
- *O que aconteceu:* o `qwen3` gera um raciocínio interno antes da resposta, e esse raciocínio também consome tokens. Com um limite baixo, a resposta poderia ser cortada ou sair vazia.
- *Como foi identificado:* na revisão da documentação do parâmetro `num_predict`, ao torná-lo configurável.
- *Como foi tratado:* o padrão ficou em 4096, e o README explica o efeito. A remoção do bloco `<think>` da resposta já existia desde o Básico.

---

## 5. Uso de IA no desenvolvimento

| Ferramenta | Tarefa delegada | Resultado aproveitado | Correções ou alterações | Verificação |
|---|---|---|---|---|
| Claude Code (Anthropic) | Revisar a primeira versão do código e do README | Remoção de `verify=False`, correção do `git clone` no README, README completo | A autora testou com o Ollama local e substituiu o exemplo de saída, que era ilustrativo, pela saída real | Execução real com `qwen3:4b` |
| Claude Code | Diagnosticar a falha de instalação do Ollama | Identificou o VS Code em Flatpak e indicou o terminal do sistema | — | Instalação concluída e `ollama pull` com sucesso |
| Claude Code | Reorganizar o código em módulos e tratar erros (Intermediário) | Pacote `flashcards/`, erros com mensagens e testes simulados | O erro de SSL detectado pelos testes foi corrigido. _Autora: descrever o que revisou ou alterou_ | `pytest` (46 testes) e revisão do pull request #2 |
| Claude Code | Parâmetros configuráveis, registros, validação em ambiente limpo e rascunho deste relatório (Avançado) | Variáveis `LLM_TEMPERATURE`, `LLM_MAX_TOKENS`, `LLM_PROMPT_ARQUIVO` e `LOG_*`; README e relatório | O padrão de tokens subiu para 4096. _Autora: descrever o que revisou ou alterou_ | `pytest` (58 testes), ambiente limpo com Python 3.10 e execução real |
| _Outra ferramenta, se usada (ex.: GitHub Copilot)_ | _preencher_ | _preencher_ | _preencher_ | _preencher_ |

---

## 6. Reflexão final

> _Esta seção deve ser escrita pela autora._

**Principal aprendizado:** _preencher_

**Competência mais desenvolvida** (C01 código Python, C02 Git e GitHub, C03 API REST, C04 ambiente reproduzível): _preencher_

**Aspecto que ainda precisa ser aprimorado:** _preencher_
