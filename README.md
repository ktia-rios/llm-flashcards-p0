# Gerador de Flashcards com LLM (`llm-flashcards-p0`)

Aplicação em Python, feita para o projeto P0 do Instituto Hardware, que transforma a transcrição de uma aula em flashcards de estudo (pergunta e resposta) usando um modelo de linguagem servido pelo Ollama.

🎥 **Vídeo de demonstração:** _link a ser adicionado_

📄 **Relatório de execução:** [RELATORIO_EXECUCAO.md](RELATORIO_EXECUCAO.md)

---

## 📋 Problema e proposta

| | |
|---|---|
| **Problema** | Revisar transcrições longas e desorganizadas de aulas gravadas toma muito tempo, e criar flashcards à mão a partir delas também. |
| **Usuário** | Estudantes que assistem a aulas gravadas e estudam com perguntas e respostas (estudo ativo e repetição espaçada). |
| **Entrada** | Texto da transcrição de uma aula, digitado ou colado no terminal, ou redirecionado de um arquivo. |
| **Saída** | Flashcards em Markdown, cada um com **Frente** (pergunta) e **Verso** (resposta). |
| **Por que um LLM** | Escolher o que é conceito central numa fala informal e reescrever como pergunta e resposta exige compreensão do texto. Regras fixas ou busca por palavras-chave não fazem isso bem. |
| **LLM usado** | Ollama, via API REST (`POST /api/generate`). Testado localmente com o `qwen3:4b`. O servidor institucional da Devel usa o `qwen3.5:9b-q4_K_M`, da mesma família. |

---

## ⚙️ Como funciona

1. Lê a configuração do arquivo `.env` e confere se ela é válida.
2. Lê a transcrição do terminal e recusa texto vazio.
3. Monta a solicitação: as instruções do arquivo `prompts/flashcards.txt`, a transcrição e os parâmetros de geração.
4. Envia ao Ollama e traduz qualquer falha numa mensagem compreensível.
5. Confere a resposta (formato, conteúdo vazio) e remove o raciocínio interno `<think>` que modelos Qwen às vezes incluem.
6. Mostra os flashcards e grava um registro da execução, sem conteúdo sensível.

Cada etapa fica em um módulo próprio:

| Módulo | Responsabilidade |
|---|---|
| `flashcards/entrada.py` | Captura da entrada e bloqueio de texto vazio |
| `flashcards/config.py` | Carregamento e validação da configuração |
| `flashcards/requisicao.py` | Preparação da solicitação: prompt, corpo e cabeçalhos |
| `flashcards/cliente.py` | Chamada HTTP ao modelo e tradução das falhas |
| `flashcards/resposta.py` | Tratamento da resposta |
| `flashcards/saida.py` | Apresentação do resultado e das mensagens de erro |
| `flashcards/registro.py` | Registros da execução, sem dados sensíveis |
| `flashcards/erros.py` | Erros previsíveis, cada um com uma mensagem para o usuário |
| `main.py` | Ponto de entrada: só coordena as etapas |
| `prompts/flashcards.txt` | Instruções enviadas ao modelo (editável sem mexer no código) |

### Limites do projeto

- Aplicação de terminal: não tem interface web nem gráfica.
- Usa um único LLM por vez e uma única chamada por execução.
- Só aceita texto. Áudio, vídeo e PDF precisam ser convertidos em texto antes.
- Mostra os flashcards na tela. Não salva em arquivo nem exporta para aplicativos como o Anki.
- Não guarda histórico, não tem usuários e não tem banco de dados.

---

## 🧰 Versões utilizadas

| Item | Versão |
|---|---|
| Python | 3.10 ou superior (validado com 3.10.20 e 3.13) |
| `requests` | 2.34.2 (chamada HTTP à API do Ollama) |
| `python-dotenv` | 1.2.3 (leitura do arquivo `.env`) |
| `pytest` | 9.1.1 (testes automáticos) |
| Ollama | Versão atual do instalador oficial |
| Modelo | `qwen3:4b` (local) ou `qwen3.5:9b-q4_K_M` (Devel) |

O mínimo é Python 3.10 porque o código usa a sintaxe de tipos `str | None`.

---

## 🚀 Instalação

### 1. Pré-requisitos

- Python 3.10 ou superior e Git.
- Um servidor Ollama acessível, que pode ser:
  - **o Ollama no seu computador** (passo 2), para desenvolver e testar; ou
  - **o servidor institucional da Devel** (`https://llm-internal.softex:9001`), que só responde de dentro do container do portal e fica disponível 1 a 2 minutos depois que o container inicia.

### 2. Instalar o Ollama e baixar o modelo (opção local)

No Linux, use o **terminal do sistema**. Se o seu VS Code foi instalado como Flatpak, o terminal dele não tem `sudo` e a instalação falha (veja "Limitações conhecidas").

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

```bash
ollama pull qwen3:4b
```

O `qwen3:4b` ocupa cerca de 2,5 GB e roda em computadores com 8 GB de RAM ou mais. Para Windows e macOS, veja [ollama.com/download](https://ollama.com/download).

### 3. Clonar o repositório e instalar as dependências

```bash
git clone https://github.com/ktia-rios/llm-flashcards-p0.git
cd llm-flashcards-p0
```

```bash
python3 -m venv .venv
source .venv/bin/activate  # No Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## 🔧 Configuração do acesso ao LLM

Copie o modelo de configuração:

```bash
cp .env.example .env
```

Depois abra o `.env` e deixe ativa a opção que você vai usar.

### Acesso

| Variável | Ollama local | Servidor da Devel | Obrigatória |
|---|---|---|---|
| `LLM_BASE_URL` | `http://localhost:11434` | `https://llm-internal.softex:9001` | sim |
| `LLM_MODEL` | `qwen3:4b` | `qwen3.5:9b-q4_K_M` | sim |
| `LLM_TIMEOUT` | `300` | `300` | não (padrão 300 s) |
| `LLM_API_KEY` | vazio | vazio | não |
| `LLM_REQUIRE_API_KEY` | `false` | `false` | não |

Se faltar uma variável obrigatória ou se algum valor for inválido, o programa diz qual variável corrigir e encerra sem chamar o LLM.

**Sobre a credencial:** o Ollama não exige autenticação, nem o local nem o da Devel. Mesmo assim, o programa está preparado para um servidor que exija token, como um Ollama atrás de um proxy:
- se `LLM_API_KEY` estiver preenchida, ela é enviada no cabeçalho `Authorization: Bearer ...`;
- se `LLM_REQUIRE_API_KEY=true` e a chave estiver vazia, o programa encerra com o aviso de **credencial ausente**;
- se o servidor recusar a chave (HTTP 401 ou 403), o programa encerra com o aviso de **credencial inválida**.

Como o serviço usado não tem autenticação, esses dois cenários são demonstrados por **testes simulados**. A chamada real ao LLM fica para o cenário de sucesso e para as falhas de servidor e de modelo (veja "Testes").

### Parâmetros de geração e comportamento

Estes ajustes mudam o comportamento do modelo sem alterar o código:

| Variável | Padrão | Efeito |
|---|---|---|
| `LLM_TEMPERATURE` | `0.2` | De 0 a 2. Valores baixos deixam as respostas mais fiéis à transcrição; valores altos, mais variadas. |
| `LLM_MAX_TOKENS` | `4096` | Limite de tokens gerados (`num_predict` do Ollama). Modelos que "pensam" antes de responder, como o Qwen3, também gastam tokens no raciocínio, então um limite baixo pode cortar a resposta. |
| `LLM_PROMPT_ARQUIVO` | `prompts/flashcards.txt` | Arquivo com as instruções ao modelo. Você pode criar outro (por exemplo, pedindo exatamente 5 flashcards) e apontar para ele. |

### Registros da execução

| Variável | Padrão | Efeito |
|---|---|---|
| `LOG_ARQUIVO` | `logs/execucao.log` | Onde gravar os registros. A pasta `logs/` está no `.gitignore`. |
| `LOG_NIVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` ou `ERROR`. |

Os registros guardam horário, etapa, modelo, servidor (só protocolo, host e porta), tamanho da entrada e da saída, código HTTP, duração e tipo de erro. **Nunca guardam** a transcrição, os flashcards, o prompt, a credencial ou dados pessoais. Exemplo:

```text
2026-12-06 18:31:18,551 INFO execucao inicio
2026-12-06 18:31:18,551 INFO config ok servidor=http://localhost:11434 modelo=qwen3:4b temperatura=0.2 max_tokens=4096 credencial=nao
2026-12-06 18:31:18,552 INFO entrada ok caracteres=611
2026-12-06 18:31:18,552 INFO chamada_llm inicio servidor=http://localhost:11434 modelo=qwen3:4b timeout=300s
2026-12-06 18:31:18,556 INFO chamada_llm fim status=200 duracao=0.00s
2026-12-06 18:31:18,556 INFO resposta ok caracteres=66
2026-12-06 18:31:18,556 INFO execucao fim status=sucesso
```

> Este exemplo de registro veio de uma execução com servidor simulado, por isso a duração aparece como zero.

---

## ▶️ Execução

Com o arquivo de exemplo incluído no repositório:

```bash
python3 main.py < transcricao_exemplo.txt
```

Ou digitando ou colando o texto no terminal. Ao terminar, pressione Enter e depois `Ctrl+D` (no Windows, `Ctrl+Z` e Enter):

```bash
python3 main.py
```

---

## 📝 Exemplo de entrada e saída

**Entrada** (`transcricao_exemplo.txt`):

```text
Hoje vamos falar sobre a camada de transporte no modelo OSI. Essa camada é responsável pelo transporte de dados de forma confiável entre dois hosts na rede.
Os dois principais protocolos dessa camada são o TCP e o UDP.
O TCP é um protocolo orientado à conexão, o que significa que ele estabelece uma sessão antes de enviar os dados, garante a entrega na ordem correta e faz controle de erros.
Já o UDP é um protocolo não orientado à conexão. Ele envia os pacotes sem garantia de entrega ou ordem, tornando-se muito mais rápido e ideal para transmissões em tempo real, como streaming de vídeo ou jogos online.
```

**Saída real** (Ollama local, `qwen3:4b`):

```text
=== Gerador de Flashcards de Estudo ===

Conectando ao modelo: qwen3:4b em http://localhost:11434

Processando transcrição com a LLM... Por favor, aguarde.

=== Flashcards Gerados ===

**Frente**
Qual é a principal função da camada de transporte no modelo OSI?

**Verso**
Transportar dados de forma confiável entre dois hosts na rede.

**Frente**
Quais são os dois principais protocolos utilizados na camada de transporte do modelo OSI?

**Verso**
TCP e UDP.

**Frente**
Como o TCP garante a entrega confiável dos dados?

**Verso**
O TCP estabelece uma conexão antes de enviar os dados, garante a entrega na ordem correta e realiza controle de erros.

**Frente**
Quais características do UDP o tornam adequado para aplicações em tempo real?

**Verso**
É um protocolo não orientado à conexão, não garante entrega ou ordem dos pacotes, sendo mais rápido e ideal para transmissões em tempo real, como streaming de vídeo e jogos online.
```

> O texto gerado pode variar a cada execução e entre modelos.

**Exemplo de erro** (Ollama desligado):

```text
[Erro] Não foi possível conectar à LLM em http://localhost:11434.
- Ollama local: confira se ele está rodando (comando: ollama list).
- Container da Devel: a LLM leva 1 a 2 minutos para iniciar. Aguarde e tente de novo.
```

---

## 🧪 Testes

### Testes simulados (automáticos, sem LLM)

Estes testes substituem a chamada HTTP por respostas falsas. Por isso, rodam em segundos, sem internet e sem o Ollama:

```bash
python3 -m pytest -v
```

| Arquivo | O que verifica |
|---|---|
| `tests/test_config.py` | Configuração válida; variável ausente; URL, timeout, temperatura e limite de tokens inválidos; arquivo de prompt inexistente ou vazio; prompt personalizado; **credencial ausente**; chave ausente da representação da configuração |
| `tests/test_fluxo.py` | Entrada vazia bloqueada; preparação do payload (parâmetros) e dos cabeçalhos; **credencial inválida** (401/403) sem expor a chave; servidor fora do ar ou indisponível (502/503/504); timeout; modelo inexistente; certificado HTTPS inválido; falha de comunicação; resposta que não é JSON, vazia ou em formato inesperado |
| `tests/test_main.py` | Fluxo completo com sucesso; encerramento controlado (sem rastreamento técnico) para configuração ausente, credencial ausente e entrada vazia; registros sem transcrição, resposta, credencial ou senha da URL |

### Testes reais (manuais, com o Ollama)

| Situação | Como reproduzir | Resultado esperado |
|---|---|---|
| Sucesso | `python3 main.py < transcricao_exemplo.txt` | Flashcards gerados (veja o exemplo acima) |
| Modelo inexistente | `LLM_MODEL=nao-existe` no `.env` | Mensagem pedindo `ollama pull nao-existe` |
| Servidor fora do ar | Parar o Ollama (`sudo systemctl stop ollama`) e executar | Mensagem "Não foi possível conectar à LLM" |
| Entrada vazia | `python3 main.py` e `Ctrl+D` sem digitar | Mensagem "Nenhuma transcrição foi fornecida" |

Os resultados obtidos estão no [RELATORIO_EXECUCAO.md](RELATORIO_EXECUCAO.md).

---

## ⚠️ Erros comuns

| Mensagem | Causa provável | O que fazer |
|---|---|---|
| `A variável ... não está configurada` | O `.env` não existe ou falta uma variável | `cp .env.example .env` e preencha os valores |
| `... deve ser ...` (valor inválido) | Valor fora do formato esperado no `.env` | Corrija a variável indicada na mensagem |
| `LLM_API_KEY está vazia` | `LLM_REQUIRE_API_KEY=true` sem chave | Preencha a chave ou use `LLM_REQUIRE_API_KEY=false` |
| `O servidor recusou a credencial` | A chave está errada ou expirou | Confira `LLM_API_KEY` |
| `Não foi possível conectar à LLM` | O Ollama não está rodando, ou a LLM do container ainda está iniciando | Rode `ollama list` para conferir o Ollama local. No container da Devel, aguarde 1 a 2 minutos |
| `O modelo '...' não foi encontrado` | O modelo do `.env` não foi baixado | `ollama pull <nome-do-modelo>` |
| `A LLM não respondeu em 300 segundos` | O modelo é pesado demais para o computador ou o texto é muito longo | Use um modelo menor ou aumente `LLM_TIMEOUT` |
| `Não foi possível validar o certificado HTTPS` | Endereço errado ou certificado não confiável | Confira `LLM_BASE_URL` |
| `A LLM retornou uma resposta vazia` | O modelo não gerou texto | Execute de novo ou aumente `LLM_MAX_TOKENS` |

---

## 🚧 Limitações conhecidas

- **Plataforma institucional indisponível:** durante o desenvolvimento, a página do laboratório da Devel não carregou. Por isso, a aplicação foi testada apenas com o Ollama local (`qwen3:4b`), não com o `qwen3.5:9b-q4_K_M` institucional. O código usa a mesma API nos dois casos, e basta trocar o `.env`.
- **Qualidade depende do modelo:** um modelo pequeno pode gerar perguntas óbvias, repetir conceitos ou, raramente, incluir informação que não está na transcrição. A temperatura baixa (0.2) reduz, mas não elimina, esse risco. Revise os flashcards antes de estudar.
- **Formato da saída não é garantido:** o modelo segue as instruções do prompt, mas o formato exato de Frente/Verso pode variar entre execuções e modelos.
- **Transcrições muito longas:** o texto pode ultrapassar a janela de contexto do modelo ou demorar mais que o `LLM_TIMEOUT`. A aplicação não divide o texto em partes.
- **Sem nova tentativa automática:** se o LLM ainda estiver iniciando (1 a 2 min no container da Devel), é preciso executar o programa de novo.
- **VS Code em Flatpak (Linux):** o terminal do VS Code instalado como Flatpak não tem `sudo` nem o comando `ollama`. Instale e gerencie o Ollama pelo terminal do sistema. O programa Python funciona normalmente dentro do VS Code.

---

## 🔒 Segurança

- Endereço, modelo e credencial ficam no `.env`, fora do código. O `.env` está no `.gitignore`.
- O `.env.example` não contém credenciais reais.
- A verificação do certificado HTTPS fica ligada em todas as chamadas.
- A credencial nunca aparece em mensagens de erro nem nos registros.
