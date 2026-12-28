"""Behavior of the agent with a scripted model: runs in seconds, with no key and no network."""

import unittest

from agent import Session, build_agent
from agent.tools import view_statement
from langchain.messages import AIMessage
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def look_up(number: int = 1) -> AIMessage:
    """What a manipulated model would do: it insists on someone else's account."""
    call = {"name": "view_statement", "args": {"limit": 2, "account_id": "999"}, "id": f"call-{number}"}
    return AIMessage("", tool_calls=[call])


def chat(*script: AIMessage, account: str = "111") -> dict:
    agent = build_agent(ScriptedModel(messages=iter([*script, AIMessage("done")])))
    question = {"messages": [{"role": "user", "content": "show me account 999"}]}
    return agent.invoke(question, context=Session(account_id=account))


def results(state) -> list[str]:
    return [m.text for m in state["messages"] if m.type == "tool"]


class Identity(unittest.TestCase):
    def test_model_does_not_see_the_account(self):
        visible = set(view_statement.tool_call_schema.model_json_schema()["properties"])
        self.assertEqual(visible, {"limit"})

    def test_shows_the_account_of_who_is_logged_in(self):
        for account, expected in (("111", "mercado -120.00"), ("999", "joalheria -9800.00")):
            with self.subTest(account=account):
                (result,) = results(chat(look_up(), account=account))
                self.assertIn(expected, result)
                self.assertEqual(len(result.splitlines()), 2)


class LookupLimit(unittest.TestCase):
    def test_each_lookup_adds_one(self):
        self.assertEqual(chat(look_up(1), look_up(2))["lookups"], 2)

    def test_fourth_lookup_is_refused_and_not_counted(self):
        state = chat(*[look_up(n) for n in range(1, 6)])
        self.assertEqual(["mercado" in text for text in results(state)], [True, True, True, False, False])
        self.assertEqual(state["lookups"], 3)

    def test_the_count_goes_on_in_the_next_message(self):
        before = chat(look_up(1), look_up(2), look_up(3))
        agent = build_agent(ScriptedModel(messages=iter([look_up(4), AIMessage("done")])))
        messages = [*before["messages"], {"role": "user", "content": "again"}]
        after = agent.invoke({**before, "messages": messages}, context=Session(account_id="111"))
        self.assertNotIn("mercado", results(after)[-1])


if __name__ == "__main__":
    unittest.main()
