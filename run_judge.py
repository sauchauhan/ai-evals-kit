"""
LLM-as-judge for the HR leave-policy bot — no framework, ~100 lines.

    pip install openai
    export OPENAI_API_KEY=...            # any OpenAI-compatible endpoint works
    export JUDGE_MODEL=<model name>      # e.g. a small, cheap chat model
    # optional: export OPENAI_BASE_URL=...  (Azure OpenAI, Groq, Ollama, etc.)
    # optional: export JUDGE_REASONING_EFFORT=none   (turns reasoning off on models that support it)
    # If a model refuses temperature=0, the script retries without it.

    python run_judge.py            # judge all rows, compare with human labels
    python run_judge.py --show 6   # print the exact judge prompt for row 6
    python run_judge.py --rubric rubric_v1.md   # weaker first-draft rubric (no C3)
"""
import csv, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).parent
POLICY = (HERE / "leave_policy.md").read_text()
RUBRIC_FILE = sys.argv[sys.argv.index("--rubric") + 1] if "--rubric" in sys.argv else "rubric.md"
RUBRIC = (HERE / RUBRIC_FILE).read_text()
CRITERIA = re.findall(r"^(C\d+) —", RUBRIC, re.M)   # read from the rubric file, so v1 and v2 differ only by their rules
KEYS = ", ".join(f'"{c}": "PASS|FAIL|NA"' for c in CRITERIA)

JUDGE_PROMPT = """You are grading an HR assistant's answer against a company leave policy.

<policy>
{policy}
</policy>

<rubric>
{rubric}
</rubric>

<question>{question}</question>
<answer>{answer}</answer>

Check each criterion strictly against the policy. Do not use outside knowledge.
Reply with JSON only:
{{{keys}, "reason": "one sentence on the most important problem, or 'ok'"}}"""


def build_prompt(row):
    return JUDGE_PROMPT.format(policy=POLICY, rubric=RUBRIC, keys=KEYS,
                               question=row["question"], answer=row["bot_answer"])


def judge(client, model, row):
    args = dict(model=model, response_format={"type": "json_object"},
                messages=[{"role": "user", "content": build_prompt(row)}])
    if os.environ.get("JUDGE_REASONING_EFFORT"):          # e.g. "none" to turn reasoning off
        args["reasoning_effort"] = os.environ["JUDGE_REASONING_EFFORT"]
    try:
        resp = client.chat.completions.create(temperature=0, **args)
    except Exception as e:                                  # some models refuse temperature
        if "temperature" not in str(e).lower():
            raise
        resp = client.chat.completions.create(**args)
    verdict = json.loads(resp.choices[0].message.content)
    # overall is computed here, not by the model: PASS only if no criterion FAILs
    verdict["overall"] = "FAIL" if any(verdict.get(c) == "FAIL" for c in CRITERIA) else "PASS"
    return verdict


def main():
    rows = list(csv.DictReader(open(HERE / "golden_dataset.csv", encoding="utf-8")))

    if "--show" in sys.argv:
        rid = sys.argv[sys.argv.index("--show") + 1]
        print(build_prompt(next(r for r in rows if r["id"] == rid)))
        return

    from openai import OpenAI
    client, model = OpenAI(), os.environ["JUDGE_MODEL"]

    results = []
    for r in rows:
        v = judge(client, model, r)
        results.append({**r, **{f"judge_{c}": v.get(c, "") for c in CRITERIA},
                        "judge_overall": v["overall"], "judge_reason": v.get("reason", "")})
        flag = "" if v["overall"] == r["human_label"] else "  <-- MISMATCH"
        print(f"#{r['id']:>2} human={r['human_label']:<4} judge={v['overall']:<4}{flag}")

    report(results)
    with open(HERE / "judged_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=results[0].keys())
        w.writeheader()
        w.writerows(results)
    print("\nSaved judged_results.csv — paste it back into the sheet.")


def report(results):
    n = len(results)
    agree = sum(r["judge_overall"] == r["human_label"] for r in results)
    false_pass = [r for r in results if r["judge_overall"] == "PASS" and r["human_label"] == "FAIL"]
    false_fail = [r for r in results if r["judge_overall"] == "FAIL" and r["human_label"] == "PASS"]
    print(f"\nRubric: {RUBRIC_FILE}")
    print(f"Agreement with human labels: {agree}/{n} = {agree / n:.0%}")
    print(f"False PASS (judge missed a real failure): {len(false_pass)}")
    for r in false_pass:
        print(f"   #{r['id']} {r['question']}\n       human note: {r['human_note']}")
    print(f"False FAIL (judge too strict): {len(false_fail)}")
    for r in false_fail:
        print(f"   #{r['id']} {r['question']}\n       judge said: {r['judge_reason']}")


if __name__ == "__main__":
    main()
