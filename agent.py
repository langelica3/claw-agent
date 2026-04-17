import json
import subprocess
from openai import OpenAI

# 🔑 Make sure OPENAI_API_KEY is set
client = OpenAI()

MODEL = "gpt-4o-mini"

SYSTEM = """
You are a safe, truthful AI agent.

RULES:
- Only use provided tools
- Never make up information
- Always return valid JSON
- Use tools instead of guessing
- If unsure, say so

FORMAT:

Tool:
{
  "type": "tool",
  "name": "tool_name",
  "args": {}
}

Final:
{
  "type": "final",
  "content": "result"
}
"""

# ------------------------
# 🔒 SAFE TOOLS
# ------------------------

def list_tasks():
    return subprocess.run(
        ["python3", "todo.py", "list"],
        capture_output=True,
        text=True
    ).stdout


def add_task(title):
    if not isinstance(title, str):
        raise ValueError("title must be string")

    banned = [";", "&", "|", "`"]
    if any(c in title for c in banned):
        raise ValueError("invalid characters")

    return subprocess.run(
        ["python3", "todo.py", "add", title],
        capture_output=True,
        text=True
    ).stdout


TOOLS = {
    "list_tasks": list_tasks,
    "add_task": add_task,
}

# ------------------------
# 🧠 AGENT CORE
# ------------------------

def safe_parse(raw):
    try:
        return json.loads(raw), None
    except Exception as e:
        return None, str(e)


def call_llm(messages):
    res = client.chat.completions.create(
        model=MODEL,
        messages=messages
    )
    return res.choices[0].message.content


def execute_tool(data):
    name = data.get("name")
    args = data.get("args", {})

    if name not in TOOLS:
        return {"error": "tool not allowed"}

    if not isinstance(args, dict):
        return {"error": "args must be dict"}

    # confirm writes
    if name == "add_task":
        confirm = input(f"Approve add_task {args}? (y/n): ")
        if confirm.lower() != "y":
            return {"error": "denied"}

    try:
        return {"result": TOOLS[name](**args)}
    except Exception as e:
        return {"error": str(e)}


def main():
    goal = input("Goal: ")

    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": goal}
    ]

    for step in range(20):
        raw = call_llm(messages)

        print(f"\n--- STEP {step} ---")
        print(raw)

        data, err = safe_parse(raw)

        if err:
            print("⚠️ bad JSON, retrying")
            messages.append({
                "role": "user",
                "content": "Return ONLY valid JSON."
            })
            continue

        if data.get("type") == "final":
            print("\n✅ DONE:", data.get("content"))
            return

        if data.get("type") != "tool":
            print("❌ invalid type")
            return

        result = execute_tool(data)

        print("\n--- TOOL RESULT ---")
        print(result)

        messages.append({"role": "assistant", "content": raw})
        messages.append({
            "role": "user",
            "content": json.dumps({"tool_result": result})
        })


if __name__ == "__main__":
    main()
