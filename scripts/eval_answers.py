"""Check the *answers*, not just the routing.

`scripts/eval_sop.py` scores a question as correct when the retrieved excerpt contains
the expected words, so a wrong or one-line answer can still pass. This one reads the
answer text only (plus its English original for Hindi/Gujarati) and fails anything that
drops a step, misses a code, or picks the wrong row of a threshold table.

    python scripts/eval_answers.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from app import sop  # noqa: E402
from app.db import init_db  # noqa: E402

# question, words the answer must contain (case-insensitive), minimum points, label
CASES = [
    ("What do I do when error 402 appears?", ["hold", "mandate"], 3, "402 procedure"),
    ("A claim document is missing a signature. What should I do?", ["MSG-04", "Pending"], 3, "signature procedure"),
    ("Who approves a refund above ₹10,000?", ["operations manager"], 1, "refund above 10k"),
    ("Who approves a refund of ₹3,000?", ["team lead"], 1, "refund 3k"),
    ("Which form is used for a duplicate payment?", ["DP-07"], 1, "duplicate form"),
    ("What is the cut-off time for daily reconciliation?", ["6"], 1, "reconciliation cut-off"),
    ("What is the process for a duplicate payment?", ["DP-07", "Payments Control"], 3, "duplicate procedure"),
    ("त्रुटि 402 आने पर मुझे क्या करना चाहिए?", ["hold", "mandate"], 3, "hindi 402"),
    ("₹10,000 થી વધુ રિફંડ કોણ મંજૂર કરે છે?", ["operations manager"], 1, "gujarati above 10k"),
]


def main():
    init_db()
    sop.INDEX.rebuild()
    print(f"Model: {sop.llm.LLM_MODEL} (online={sop.llm.status()['online']})\n")
    ok = 0
    for q, must, min_points, label in CASES:
        r = sop.answer_question(q)
        answer = r.get("answer") or ""
        hay = (answer + " " + (r.get("answer_en") or "")).lower()
        points = len([ln for ln in answer.splitlines() if ln.strip()])
        missing = [m for m in must if m.lower() not in hay]
        good = r["status"] == "answered" and not missing and points >= min_points
        ok += good
        print(f"[{'PASS' if good else 'FAIL'}] {label}  status={r['status']} points={points}")
        if not good:
            print(f"       missing: {missing or 'too few points'}")
            print("       " + answer.replace("\n", "\n       ")[:600])
    print(f"\nAnswers good: {ok}/{len(CASES)}")


if __name__ == "__main__":
    main()
