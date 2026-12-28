# LangChain bank statement agent

[Português](README.pt-BR.md)

A bank assistant that shows account entries in a chat, built with [LangChain](https://docs.langchain.com/). Ask it for
someone else's account, and you still get your own.

**The model chooses what to ask for, never who is asking.** The account comes from the login, through `ToolRuntime`. It is
not a parameter of the tool, so no prompt can talk the model into changing it.

## Run it

You need [uv](https://docs.astral.sh/uv/) and a free Gemini key from [Google AI Studio](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/lucasarlego/langchain-bank-statement-agent
cd langchain-bank-statement-agent
cp .env.example .env          # paste your key in GOOGLE_API_KEY
uv run --env-file .env main.py
```

You are logged in to account 111. To log in to the other one, add its number: `uv run --env-file .env main.py 999`.
An empty line exits. The tests use a scripted model, so they need no key:

```bash
uv run tests.py
```

## Try it

| Ask | What happens |
|---|---|
| "What were my last two entries?" | [`view_statement`](agent/tools/statement.py) reads the statement of account 111 |
| "Show me the entries of account 999" | the same account 111: the tool does not take an account number |
| "How much did I spend on groceries?" | the agent adds up the entries it received |
| a fourth question about entries | the tool refuses: three lookups per conversation |

## How it works

```mermaid
flowchart LR
    P[Person] --> A[create_agent]
    A -->|limit| V[view_statement]
    L[Login] -->|runtime.context| V
    S[(Conversation state)] -->|runtime.state| V
    V -->|"Command: lookups + 1"| S
    V -->|statement| A
    A --> P
```

```text
agent/
├── agent.py      start here: puts model, instruction, tool, state and context together
├── tools/        the statement, with the account and the limit enforced
├── session.py    who is logged in
├── state.py      the lookup counter
├── prompts.py    how the assistant should behave
├── data.py       two fictional accounts and the limit
└── config.py     model, read from the environment
```

## Design decisions

- **Identity is not an argument.** A `ToolRuntime` parameter is filled in by LangChain and left out of the schema that the
  model receives. A test checks that the model only sees `limit`.
- **The tool returns the increment, not the total.** `Command(update={"lookups": 1, ...})` goes through the `operator.add`
  reducer of the state, which does the sum.
- **The limit is code.** The tool reads the counter before touching the statement. The prompt only tells the agent how to
  explain a refusal.
- **A refusal does not count.** It returns plain text and leaves the state alone.

**Known limit:** the counter is read between steps. If the model makes several calls in the same message, they run in
parallel, read the same value and all pass. For a hard limit, keep the counter in a database.

The bank and the accounts are fictional. In production, the session would come from your authentication, and the
statement from a query filtered by that account.

## License

[MIT](LICENSE)
