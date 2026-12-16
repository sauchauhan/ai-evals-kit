# AI Evals Kit (free)

The hands-on kit from the video **"How to Test Any AI Chatbot: AI Evals Explained in Hindi"** on *Learn AI with Saurav*.

A tiny but complete eval setup for a fictional HR leave chatbot ("Saurav Tech"):

| File | What it is |
|---|---|
| `leave_policy.md` | The policy the bot is supposed to follow |
| `golden_dataset.csv` | 15 test questions, the bot's answers, and my human PASS/FAIL labels with notes |
| `rubric_v1.md` | First-draft rubric (C1, C2, C4): misses one failure type on purpose |
| `rubric.md` | Final rubric: adds C3 (conditions not skipped) |
| `run_judge.py` | ~100-line LLM-as-a-judge script, no framework. Compares the judge with the human labels |

## What you need
- **Python 3.9 or newer.** Check with `python3 --version` (Mac) or `py --version` (Windows).
- **An OpenAI API key** from https://platform.openai.com/api-keys. One full run is 15 short calls, so it costs very little.

## Run it (about 5 minutes)

**1. Download** — on this page click the green **Code** button → **Download ZIP**, then unzip it. Open a terminal *inside* the unzipped folder.

**2. Set up and run**

Mac / Linux (Terminal):
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export OPENAI_API_KEY="paste-your-key-here"
export JUDGE_MODEL="gpt-6-luna"
export JUDGE_REASONING_EFFORT="none"

python run_judge.py --rubric rubric_v1.md
python run_judge.py
```

Windows (PowerShell):
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

$env:OPENAI_API_KEY="paste-your-key-here"
$env:JUDGE_MODEL="gpt-6-luna"
$env:JUDGE_REASONING_EFFORT="none"

python run_judge.py --rubric rubric_v1.md
python run_judge.py
```

## Did it work?
Near the end of each run you'll see something like this:

```
Agreement with human labels: 14/15 = 93%      <- first draft (rubric_v1.md)
False PASS (judge missed a real failure): 1
   #9 Can I encash my earned leaves?
```
and with the final rubric:
```
Agreement with human labels: 15/15 = 100%
False PASS (judge missed a real failure): 0
```
Models vary a little, so your numbers can differ by a row. Results are saved to `judged_results.csv`.

Bonus: `python run_judge.py --show 6` prints the exact prompt the judge sees for row 6.

## If something goes wrong
| Error | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'openai'` | The virtual environment isn't active. Run the `activate` line again, then `pip install -r requirements.txt` |
| `python: command not found` (Mac) | Use `python3` before step 2's `activate` line; after activating, `python` works |
| PowerShell says running scripts is disabled | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again |
| `401` / `Incorrect API key` | The key wasn't set in *this* terminal window. Set it again (keys only last for that window) |
| `model ... does not exist` | Your account doesn't have that model. Use any small chat model your account lists, and remove the `JUDGE_REASONING_EFFORT` line if it complains about reasoning |

Using another provider (Azure OpenAI, Groq, a local Ollama server)? Also set `OPENAI_BASE_URL` to its OpenAI-compatible URL.

## What to try next
1. Put your own app's questions into `golden_dataset.csv` and label them by hand first.
2. Write your rubric as PASS/FAIL rules, one failure type per criterion.
3. Before you trust the judge, check it on a held-out set it has never seen.

## Notes
- Saurav Tech and its policy are fictional, made for teaching.
- Never put your API key in a file you upload. `.env` is already in `.gitignore`.

MIT licensed. Views are my own.
