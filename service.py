from flask import Flask, jsonify, request
from flask_cors import CORS
from graph.workflow import build_graph
from agents.memory_agent import MemoryAgent

app = Flask(__name__)
CORS(app)

graph_app = build_graph()
memory_agent = MemoryAgent()


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})

@app.get("/api/links")
def links():
    return jsonify({
        "github": "https://github.com/pq36/test_repo/issues",
        "calendar": "https://calendar.google.com",
    })

@app.post("/api/chat")
def chat():
    payload = request.get_json(force=True) or {}
    user_input = payload.get("input", "").strip()
    mode = payload.get("mode", "user")

    if not user_input and mode != "email":
        return jsonify({"error": "input is required"}), 400

    result = graph_app.invoke({
        "mode": mode,
        "input": user_input,
    })

    plan = result.get("plan", {})
    action = plan.get("action")
    data = plan.get("data", {})
    raw_result = result.get("result")

    # 🔥 CREATE RESULT CARD (VERY IMPORTANT FOR UI)
    result_card = None

    if action == "create_task":
        result_card = {
            "type": "github",
            "title": data.get("title", "Task Created"),
            "subtitle": "GitHub issue created successfully",
            "link": raw_result  # issue URL
        }

    elif action == "schedule_event":
        result_card = {
            "type": "calendar",
            "title": data.get("title", "Event Scheduled"),
            "subtitle": "Added to Google Calendar",
            "link": raw_result
        }

    elif action == "none":
        result_card = {
            "type": "note",
            "title": "Note Saved",
            "subtitle": user_input,
            "link": None
        }

    elif action == "get_tasks":
        result_card = {
            "type": "task",
            "title": "Fetched Tasks",
            "subtitle": "Showing GitHub issues",
            "link": None
        }

    # 🔥 EMAIL MODE RESPONSE (SPECIAL UX)
    if mode == "email":
        result_card = {
            "type": "info",
            "title": "Email Scan Completed",
            "subtitle": "Processed latest emails and extracted actions",
            "link": None
        }

    return jsonify({
        "success": True,
        "input": result.get("input"),
        "context": result.get("context"),
        "plan": plan,
        "result": raw_result,
        "result_card": result_card,
        "source": result.get("source"),
        "timestamp": result.get("timestamp"),
    })


@app.get("/api/history")
def history():
    items = memory_agent.recent(20)
    for item in items:
        item["_id"] = str(item["_id"])
    return jsonify({"items": items})


if __name__ == "__main__":
    app.run(debug=True, port=5000, use_reloader=False)
