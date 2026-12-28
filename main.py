"""Bank statement assistant: chat in the terminal. Usage: main.py [ACCOUNT]"""

import sys

from agent import Session, build_agent


def main() -> None:
    # Plays the part of the login: in a real system, the server knows who is authenticated.
    session = Session(account_id=sys.argv[1] if len(sys.argv) > 1 else "111")
    agent, state = build_agent(), {"messages": []}
    print(f"Logged in to account {session.account_id}")
    while text := input("\nyou > ").strip():  # an empty line exits
        messages = [*state["messages"], {"role": "user", "content": text}]
        state = agent.invoke({**state, "messages": messages}, context=session)
        print("agent >", state["messages"][-1].text)


if __name__ == "__main__":
    main()
