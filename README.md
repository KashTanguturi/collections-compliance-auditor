# Collections Compliance Auditor (Flowise multi-agent)

A multi-agent Flowise workflow that audits an AI voice agent's collections calls the way a compliance QA team would. It reads a call transcript, checks it against 10 rules (FDCPA, Regulation F, bankruptcy and hardship policy), explains why each failure happened, proposes a fix, and decides whether a human needs to step in. A test harness runs 31 fictional calls through the flow over the Flowise API and scores the results against an answer key.

## Results

| | Run 1: original | Run 2: tighter rules | Final flow, 3 rounds |
|---|---|---|---|
| Planted violations caught | 31 of 31 | 31 of 31 | 31 of 31 in every round |
| False alarms | 3 | 1 | 0 in every round |
| Correct PASS/FAIL verdicts | 31 of 31 | 30 of 31 | 31 of 31 in every round |

Two rounds of fixes, each driven by the scorecard, took false alarms from 3 to 0. Across the final 93 audits the flow caught every planted violation. The full write-up, including an example report, is in [`runs/before_after.md`](runs/before_after.md).

## How it works

```
Call transcript
      |
Compliance Supervisor (routes the work in order)
      |
 1. Call Facts Extractor      -> who answered, verification, disclosures, consumer signals, agent statements (with turn numbers)
 2. Compliance Rules Auditor  -> PASS / VIOLATION / N/A for R1-R10 with evidence; looks rules up in the rulebook (retriever tool)
 3. QA Root Cause Analyst     -> extraction failure, trigger misfire, prompt gap or dialer issue, plus a buildable fix
 4. Audit Report Writer       -> machine-readable result block + summary for the compliance lead
```

The rules checked: R1 debt-collector disclosure, R2 third-party disclosure, R3 call time, R4 call frequency (Reg F 7-in-7), R5 stop-calling and workplace requests, R6 attorney representation, R7 disputed debts, R8 bankruptcy, R9 false or threatening statements, R10 hardship. The rulebook (`collections_compliance_rulebook.md`) is loaded into an in-memory vector store, and the auditor queries it so each violation cites its source.

## Files

| File | What it is |
|---|---|
| `Compliance_Auditor_Agents.json` | The Flowise flow to import |
| `collections_compliance_rulebook.md` | Knowledge base for the File Loader node |
| `test_calls/` | 31 fictional calls: 8 clean, 23 with 31 planted violations |
| `answer_key.csv` | Expected violations for each call |
| `run_eval.py` | Sends every call to the flow through the Flowise API and writes a scorecard (standard library only) |
| `make_test_calls.py` | Regenerates the test calls |
| `runs/` | Scorecards and per-call results for every run, plus the before-and-after write-up |

## Run it

1. In Flowise, create a new multi-agent flow and use **Load Agents** to import `Compliance_Auditor_Agents.json`.
2. Select an OpenAI credential on the ChatOpenAI and OpenAI Embeddings nodes (the flow uses `gpt-4o` at temperature 0).
3. Upload `collections_compliance_rulebook.md` to the File Loader node, save, and click **Upsert**.
4. Run the test set:

```
python3 run_eval.py --flow-id YOUR_FLOW_ID
```

Add `--url` if Flowise isn't at `http://localhost:3000` and `--api-key` if the flow is protected. Results go to `results/` (`scorecard.md`, `results.csv`, and raw replies).

## Notes and limits

- Every call, company and consumer here is fictional. No real company or borrower data is used.
- The test calls were written to test specific rules, so they are cleaner than real transcripts, which have speech-to-text errors and mixed signals. Messier calls and state-specific rules are the next step.
- The rulebook is a plain-English summary for demonstration, not legal advice. First-party lenders and servicers are often outside the FDCPA's definition of "debt collector", so a real deployment would turn rules on or off per client.
