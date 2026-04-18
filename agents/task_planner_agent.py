import json
import re
from utils.gemini_client import get_gemini_model

SYSTEM_PROMPT = """
You are an AI freelancer productivity assistant.

Convert user input into structured JSON.

Available actions:
1. create_task
2. schedule_event
3. get_tasks
4. complete_task
5. none

Format examples:

Task:
{
  "action": "create_task",
  "data": {
    "title": "...",
    "body": "...",
    "priority": "low/medium/high"
  }
}

Calendar:
{
  "action": "schedule_event",
  "data": {
    "title": "...",
    "description": "...",
    "start_time": "YYYY-MM-DDTHH:MM:SS",
    "end_time": "YYYY-MM-DDTHH:MM:SS"
  }
}

Rules:
- add/create/task/todo/remind → create_task
- meeting/schedule/calendar/time/date → schedule_event
- show/list → get_tasks
- done/completed/close → complete_task
- informational statements like "there is a holiday tomorrow" → none
- Output ONLY valid JSON
"""

class PlannerAgent:
    def __init__(self):
        self.llm = get_gemini_model()

    def plan(self, user_input: str, context: str = ""):
        prompt = f"""
{SYSTEM_PROMPT}

Context:
{context}

User Input:
{user_input}
"""
        response = self.llm.invoke(prompt)
        output = response.content.strip()

        if "```" in output:
            output = output.split("```")[1]
            output = output.replace("json", "").strip()

        output = re.sub(r'[\u200b-\u200f\u202a-\u202e]', '', output)

        try:
            return json.loads(output)
        except Exception:
            return {"error": "Invalid JSON", "raw_output": output}