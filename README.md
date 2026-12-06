# LLM Flashcards Generator (`llm-flashcards-p0`)

Aplicação em Python desenvolvida para o projeto P0 do curso do Instituto Hardware. A ferramenta recebe a transcrição textual de uma aula e utiliza um modelo de linguagem (LLM) hospedado localmente ou em servidor interno (Ollama) para gerar um conjunto de flashcards de estudo no formato Pergunta e Resposta em Markdown.

---

## 📋 Decisões de Projeto

- **Problema:** Estudantes gastam tempo excessivo revisando transcrições longas e desorganizadas de aulas gravadas.
- **Público-alvo:** Estudantes e praticantes de estudo ativo que utilizam repetição espaçada.
- **Entrada:** Texto contendo a transcrição da aula (via entrada padrão/terminal).
- **Saída:** Conjunto de flashcards (`Frente` e `Verso`) em formato Markdown.
- **Por que LLM?** A tarefa exige compreensão semântica para discernir conceitos centrais e resumi-los em pares de pergunta/resposta.
- **Provedor/Interface:** API REST nativa do servidor Ollama (`/api/generate`).
- **Parâmetros:** `temperature: 0.2` (para reduzir alucinações e manter fidelidade ao conteúdo falado).

---

## 🚀 Como Configurar e Executar (Nível Básico)

### 1. Pré-requisitos
- Python 3.10 ou superior.
- Git instalado.
- Um servidor Ollama acessível. Há duas opções:
  - **Ollama no seu computador**, para desenvolver e testar (veja o passo 2).
  - **Servidor institucional da Devel** (`https://llm-internal.softex:9001`, modelo `qwen3.5:9b-q4_K_M`). Ele só responde de dentro do container do portal e fica disponível 1 a 2 minutos depois que o container inicia.

### 2. Instalar o Ollama e baixar um modelo (opção local)

No Linux:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

```bash
ollama pull qwen3:4b
```

O `qwen3:4b` é da mesma família do modelo institucional e ocupa cerca de 3 GB de memória, então roda em computadores com 8 GB de RAM ou mais. Para outros sistemas, veja [ollama.com/download](https://ollama.com/download).

### 3. Clonar o repositório e criar o ambiente virtual

```bash
git clone https://github.com/ktia-rios/llm-flashcards-p0.git
cd llm-flashcards-p0
```

```bash
python3 -m venv .venv
source .venv/bin/activate  # No Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 4. Configurar o arquivo `.env`

Copie o modelo de configuração:

```bash
cp .env.example .env
```

Abra o `.env` e deixe ativa a opção que você vai usar:

| Variável | Ollama local | Servidor da Devel |
|---|---|---|
| `LLM_BASE_URL` | `http://localhost:11434` | `https://llm-internal.softex:9001` |
| `LLM_MODEL` | `qwen3:4b` | `qwen3.5:9b-q4_K_M` |
| `LLM_TIMEOUT` | `300` | `300` |

O arquivo `.env` está no `.gitignore` e nunca é enviado ao GitHub.

### 5. Executar

Com o arquivo de exemplo incluído no repositório:

```bash
python3 main.py < transcricao_exemplo.txt
```

Ou digitando/colando o texto no terminal. Ao terminar, pressione Enter e depois `Ctrl+D` (no Windows, `Ctrl+Z` e Enter):

```bash
python3 main.py
```

### 6. Exemplo de saída

Saída real obtida com `transcricao_exemplo.txt` (aula sobre a camada de transporte), usando o Ollama local com `qwen3:4b`:

```text
=== Gerador de Flashcards de Estudo (Nível Básico) ===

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

---

## ⚠️ Erros comuns

| Mensagem | Causa provável | O que fazer |
|---|---|---|
| `Não foi possível conectar à LLM` | O Ollama não está rodando, ou a LLM do container ainda está iniciando | Rode `ollama list` para conferir o Ollama local. No container da Devel, aguarde 1 a 2 minutos |
| `O modelo '...' não foi encontrado` | O modelo do `.env` não foi baixado | `ollama pull <nome-do-modelo>` |
| `A LLM não respondeu em 300 segundos` | O modelo é pesado demais para o computador ou o texto é muito longo | Use um modelo menor ou aumente `LLM_TIMEOUT` no `.env` |

---

## 🔒 Segurança

- Endereço e modelo da LLM ficam no `.env`, fora do código.
- A verificação do certificado HTTPS fica ligada em todas as chamadas.

---

## 📝 Observação sobre o LLM utilizado

O projeto foi desenvolvido para o servidor institucional da Devel (`qwen3.5:9b-q4_K_M`). Durante o desenvolvimento, a plataforma do laboratório ficou indisponível, então os testes foram feitos com o Ollama local usando o `qwen3:4b`, da mesma família de modelos. O código usa a mesma API (`/api/generate`) nos dois casos; para trocar de servidor basta alterar o `.env`.
