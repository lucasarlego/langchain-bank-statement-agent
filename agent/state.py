"""What the conversation keeps besides the messages."""

import operator
from typing import Annotated, NotRequired

from langchain.agents import AgentState


class State(AgentState):
    lookups: NotRequired[Annotated[int, operator.add]]  # what a tool returns is added to the current value
