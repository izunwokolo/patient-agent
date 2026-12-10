import json, anthropic
from dotenv import load_dotenv
from tools import TOOL_FUNCTIONS
from prompts import SYSTEM_PROMPT

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"
MAX_STEPS = 8

TOOLS = [
  {"name": "search_records",
   "description": "Keyword search of patient records. Use for specific questions (e.g., a symptom or provider).",
   "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
  {"name": "build_timeline",
   "description": "Return records in date order, optionally filtered by date range (YYYY-MM-DD) or type "
                  "(visit, symptom, medication, note). Also lists undated records.",
   "input_schema": {"type": "object", "properties": {
        "start_date": {"type": "string"}, "end_date": {"type": "string"}, "record_type": {"type": "string"}}}},
  {"name": "review_medications",
   "description": "Return all medication records and flag conflicting or missing dose/frequency/date info.",
   "input_schema": {"type": "object", "properties": {}}},
]

def run_agent(user_request: str, verbose: bool = True):
    messages = [{"role": "user", "content": user_request}]
    trace = []
    for step in range(MAX_STEPS):
        resp = client.messages.create(model=MODEL, max_tokens=1500, system=SYSTEM_PROMPT,
                                      tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": resp.content})
        if resp.stop_reason != "tool_use":
            answer = "".join(b.text for b in resp.content if b.type == "text")
            return {"answer": answer, "trace": trace}
        results = []
        for block in resp.content:
            if block.type == "tool_use":
                fn = TOOL_FUNCTIONS.get(block.name)
                try:
                    out = fn(**block.input) if fn else {"error": f"unknown tool {block.name}"}
                except Exception as e:
                    out = {"error": str(e)}
                trace.append({"step": step + 1, "tool": block.name, "args": block.input, "result": out})
                if verbose:
                    print(f"[step {step+1}] {block.name}({block.input}) -> {json.dumps(out)[:300]}")
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(out)})
        messages.append({"role": "user", "content": results})
    return {"answer": "Stopped: step limit reached.", "trace": trace}