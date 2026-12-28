"""Composition only: puts model, prompt, tool, state and context together."""

from langchain.agents import create_agent

from .config import MODEL
from .prompts import INSTRUCTION
from .session import Session
from .state import State
from .tools import view_statement


def build_agent(model=MODEL):
    return create_agent(
        model,
        tools=[view_statement],
        system_prompt=INSTRUCTION,
        state_schema=State,  # what tools find in runtime.state
        context_schema=Session,  # what tools find in runtime.context
    )
