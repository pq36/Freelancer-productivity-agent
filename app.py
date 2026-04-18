from graph.workflow import build_graph


def main():
    app = build_graph()

    print("\n🤖 Multi-Agent Orchestrator (FINAL)\n")

    while True:
        mode = input("Mode (user/email): ").strip().lower()

        if mode == "exit":
            break

        if mode == "email":
            state = {"mode": "email"}
        else:
            user_input = input("You: ").strip()
            if user_input.lower() == "exit":
                break
            state = {"mode": "user", "input": user_input}

        result = app.invoke(state)

        print("\n🧠 Plan:", result.get("plan"))

        if result.get("result"):
            print("✅ Result:", result.get("result"))

        print("\n---\n")


if __name__ == "__main__":
    main()