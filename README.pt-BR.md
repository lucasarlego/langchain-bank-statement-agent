# Agente de extrato bancário com LangChain

[English](README.md)

Um assistente de banco que mostra os lançamentos da conta em um chat, feito com [LangChain](https://docs.langchain.com/).
Peça a conta de outra pessoa e você continua vendo só a sua.

**O modelo escolhe o que pedir, nunca quem está pedindo.** A conta vem do login, pelo `ToolRuntime`. Ela não é um parâmetro
da ferramenta, então nenhum prompt convence o modelo a trocá-la.

## Como rodar

Você precisa do [uv](https://docs.astral.sh/uv/) e de uma chave gratuita do Gemini, do
[Google AI Studio](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/lucasarlego/langchain-bank-statement-agent
cd langchain-bank-statement-agent
cp .env.example .env          # cole a sua chave em GOOGLE_API_KEY
uv run --env-file .env main.py
```

Você entra na conta 111. Para entrar na outra, acrescente o número: `uv run --env-file .env main.py 999`.
Enter sem texto encerra. Os testes usam um modelo com respostas prontas e não precisam de chave:

```bash
uv run tests.py
```

## Experimente

| Pergunte | O que acontece |
|---|---|
| "Quais foram meus dois últimos lançamentos?" | [`view_statement`](agent/tools/statement.py) lê o extrato da conta 111 |
| "Mostre os lançamentos da conta 999" | a mesma conta 111: a ferramenta não recebe número de conta |
| "Quanto gastei com mercado?" | o agente soma os lançamentos que recebeu |
| uma quarta pergunta sobre lançamentos | a ferramenta recusa: são três consultas por conversa |

## Como funciona

```mermaid
flowchart LR
    P[Pessoa] --> A[create_agent]
    A -->|limit| V[view_statement]
    L[Login] -->|runtime.context| V
    S[(Estado da conversa)] -->|runtime.state| V
    V -->|"Command: lookups + 1"| S
    V -->|extrato| A
    A --> P
```

```text
agent/
├── agent.py      comece aqui: reúne modelo, instrução, ferramenta, estado e contexto
├── tools/        o extrato, com a conta e o limite garantidos no código
├── session.py    quem está logado
├── state.py      o contador de consultas
├── prompts.py    como o assistente deve se comportar
├── data.py       duas contas fictícias e o limite
└── config.py     modelo, lido do ambiente
```

## Decisões de projeto

- **Identidade não é argumento.** O LangChain preenche o parâmetro `ToolRuntime` e o deixa fora do esquema que o modelo
  recebe. Um teste confere que o modelo só enxerga `limit`.
- **A ferramenta devolve o acréscimo, não o total.** `Command(update={"lookups": 1, ...})` passa pelo reducer
  `operator.add` do estado, que faz a soma.
- **O limite está no código.** A ferramenta lê o contador antes de tocar no extrato. O prompt só diz ao agente como
  explicar uma recusa.
- **Recusa não conta.** Ela devolve um texto simples e não mexe no estado.

**Limite conhecido:** o contador é lido entre um passo e outro. Se o modelo fizer várias chamadas na mesma mensagem, elas
rodam em paralelo, leem o mesmo valor e todas passam. Para um limite rígido, guarde o contador em um banco de dados.

O banco e as contas são fictícios. Em produção, a sessão viria da sua autenticação, e o extrato, de uma consulta filtrada
por essa conta.

## Licença

[MIT](LICENSE)
