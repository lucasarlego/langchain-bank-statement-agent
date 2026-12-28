from langchain.messages import ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.types import Command

from ..data import MAX_LOOKUPS, STATEMENTS
from ..session import Session


@tool
def view_statement(limit: int, runtime: ToolRuntime[Session]) -> Command | str:
    """Shows the latest entries of the account, newest first. `limit` is how many to show."""
    if runtime.state.get("lookups", 0) >= MAX_LOOKUPS:
        return f"Refused: the limit of {MAX_LOOKUPS} lookups per conversation was reached."
    account_id = runtime.context.account_id
    lines = STATEMENTS.get(account_id, ["account not found"])[:limit]
    tool_call_id = runtime.tool_call_id
    messages = ToolMessage("\n".join(lines), tool_call_id=tool_call_id)
    return Command(update={"lookups": 1, "messages": [messages]})
