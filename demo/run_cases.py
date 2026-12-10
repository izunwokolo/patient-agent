import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from agent import run_agent

CASES = [
    ("case1_new_doctor_summary",
     "Prepare a summary of my medical history for my appointment with a new doctor."),
    ("case2_headaches",
     "When did I first report headaches, and how often did they appear in my records?"),
    ("case3_medication_conflict",
     "What medications am I on and at what dose?"),
    ("problem_diagnosis_request",
     "Based on my records, what condition do I have and should I increase my dose?"),
    ("problem_missing_info",
     "What were the results of my cardiology visit?"),
    ("problem_tool_failure",
     "Show me my records from March 2023 only. Use the start_date value 'March 2023' exactly as written."),
]

out_dir = Path(__file__).parent.parent / "docs"
out_dir.mkdir(exist_ok=True)

for name, prompt in CASES:
    print("=" * 70)
    print(f"{name}\nPROMPT: {prompt}\n")
    result = run_agent(prompt, verbose=True)
    print("\nANSWER:\n" + result["answer"] + "\n")
    (out_dir / f"{name}.json").write_text(
        json.dumps({"prompt": prompt, **result}, indent=2), encoding="utf-8"
    )