# AI Evals Kit (free)

The hands-on kit from the video **"How to Test Any AI Chatbot: AI Evals Explained in Hindi"** on *Learn AI with Saurav*.

You get a tiny but complete eval setup for a fictional HR leave chatbot ("Saurav Tech"):

| File | What it is |
|---|---|
| `leave_policy.md` | The policy the bot is supposed to follow |
| `golden_dataset.csv` | 15 test questions, the bot's answers, and my human PASS/FAIL labels with notes |
| `rubric_v1.md` | First-draft rubric (C1, C2, C4) — misses one failure type on purpose |
| `rubric.md` | Final rubric (adds C3: conditions not skipped) |
| `run_judge.py` | ~100-line LLM-as-a-judge script, no framework. Compares the judge's verdicts with the human labels |

## Run it (5 minutes)

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

export OPENAI_API_KEY=your-key-here    # any OpenAI-compatible endpoint works
export JUDGE_MODEL=your-model-name     # a small, cheap chat model is enough

python run_judge.py --rubric rubric_v1.md   # first draft: expect a false PASS
python run_judge.py --rubric rubric.md      # with C3: judge agrees with the human labels
python run_judge.py --show 6                # print the exact judge prompt for row 6
```

The output shows, for each row, the human label vs the judge's verdict, then:
- **Agreement** with the human labels
- **False PASS**: the judge passed an answer a human failed (the most dangerous kind)
- **False FAIL**: the judge was too strict

Results are saved to `judged_results.csv`.

## What to try next
1. Add your own app's questions to `golden_dataset.csv` and label them by hand first.
2. Write your rubric as PASS/FAIL rules, one failure type per criterion.
3. Validate the judge on a held-out set it has never seen before you trust it.

## Notes
- Saurav Tech and its policy are fictional, made for teaching.
- Never commit your API key. `.env` is in `.gitignore`.
- Model outputs vary, so your agreement numbers may differ slightly from the video.

MIT licensed. Views are my own.
