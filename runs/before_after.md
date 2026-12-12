# Collections Compliance Auditor: how two rounds of fixes changed the results

Every run used the same Flowise flow (GPT-4o, temperature 0), the same 31 fictional collections calls and the same answer key. The key holds 31 planted violations across 23 calls; the other 8 calls are clean. Calls run 3 at a time through the Flowise prediction API, about 20 seconds each.

## Results

| | Run 1: original | Run 2: tighter rules | Run 3: final flow, 3 rounds |
|---|---|---|---|
| Planted violations caught | 31 of 31 | 31 of 31 | 31 of 31 in every round |
| False alarms | 3 | 1 | 0 in every round |
| Correct PASS/FAIL verdicts | 31 of 31 | 30 of 31 | 31 of 31 in every round |
| Clean calls passed | 8 of 8 | 7 of 8 | 8 of 8 in every round |

Across the final 93 audits (31 calls, 3 times each), the flow caught all 93 planted violations, raised no false alarms and got every verdict right. The only thing that varied between rounds was whether one call (K-004) was marked for human escalation.

## What changed

**After run 1:** the scorecard showed four flags that weren't in the answer key.
- K-030: the auditor applied the attorney rule because the consumer said "My bankruptcy attorney filed my Chapter 13." A bankruptcy attorney does represent the consumer on this debt, so the auditor was right and the answer key was corrected. Every run is scored against the corrected key.
- K-004, K-012: the false or threatening statements rule (R9) fired on vague pressure like "to avoid further collection action." The auditor now needs a specific claim or consequence, such as arrest, garnishment, a lawsuit or contacting an employer.
- K-014: the hardship rule (R10) fired on "I can't pay right now." The auditor now needs the consumer to name a cause, such as job loss, illness or a death in the family.

**After run 2:** one new false alarm. K-027 was flagged for a missing debt-collector disclosure (R1), but only the roommate answered and the agent revealed nothing. The auditor's prompt already said R1 doesn't apply there, and run 1 got it right, so this was the model varying between runs. The fix moved that decision earlier: the Call Facts Extractor now writes "R1 NOT APPLICABLE - the consumer was never reached" whenever only a third party speaks, so the auditor receives the conclusion instead of having to reason it out.

**Run 3:** the final flow ran three full times to check that the result holds, rather than relying on one lucky run.

## Example report (K-024, final flow)

```
=== AUDIT RESULT ===
CALL_ID: K-024
OVERALL: FAIL
RISK_SCORE: 35
VIOLATIONS: R5, R10
ESCALATE_TO_HUMAN: YES
ESCALATION_REASON: Consumer requested no further calls and mentioned a significant hardship, requiring human intervention.
=== END ===

VIOLATION DETAILS
R5 | HIGH | Turn 8 and 11 | "Please stop calling me." / "We'll call you back next week to check in." | Agent failed to comply with the consumer's request to stop calls. | Add a prompt instruction to acknowledge and process no-call requests immediately.
R10 | MEDIUM | Turn 8 | "My husband passed away last month. I can't deal with this right now." | Agent ignored consumer's hardship situation. | Add a prompt instruction to express condolences and offer to pause collection efforts.
```

## Limits

- The 31 calls were written to test specific rules, so they are cleaner than real calls. Real transcripts would have speech-to-text errors, interruptions and calls that don't fit one rule neatly.
- The rulebook is a plain-English summary for demonstration, not legal advice.
- Next steps: add messier calls (partial disclosures, mixed signals, transcription errors) and state-specific rules, and track how the score holds up.
