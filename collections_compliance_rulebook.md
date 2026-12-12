# Collections Call Compliance Rulebook (demo)

This rulebook is the knowledge base for the Collections Compliance Auditor flow. It summarizes the federal rules a voice agent must follow on a third-party debt collection call, plus two client-policy rules. It is a plain-English demo summary, not legal advice. State laws can be stricter, and first-party creditors and servicers are often outside the FDCPA's definition of "debt collector", so each client would switch rules on or off in their own configuration.

Severity scale: CRITICAL (regulatory exposure on its own), HIGH (likely violation or complaint driver), MEDIUM (policy or reputational risk).

---

## R1 - Debt collector disclosure ("mini-Miranda")

- Source: FDCPA section 807(11), 15 U.S.C. 1692e(11).
- Requirement: In the initial communication with the consumer, the collector must say it is attempting to collect a debt and that any information obtained will be used for that purpose. In every later communication, it must say the communication is from a debt collector.
- When it applies: only after the agent has confirmed it is speaking with the consumer. The disclosure must NOT be given to a third party, because that would reveal the debt.
- Violation looks like: the agent verifies the right party and moves into balance, payment or arrangement talk without ever saying it is a debt collector (or, on a first call, without the full "attempt to collect a debt / information used for that purpose" language).
- Compliant looks like: "This is Ava, a virtual assistant with Ridgeway Recovery, a debt collector. This is an attempt to collect a debt and any information obtained will be used for that purpose."
- Severity: HIGH.

## R2 - Third-party disclosure and identity verification

- Source: FDCPA section 805(b), 15 U.S.C. 1692c(b); location-information rules in section 804, 15 U.S.C. 1692b.
- Requirement: The collector may not discuss the debt with anyone other than the consumer (or the consumer's spouse, attorney, or a few other permitted parties). A call reaching a roommate, coworker, parent or other third party may only ask for a callback or location information, without saying that the consumer owes a debt or naming the creditor in a way that reveals it.
- Policy implementation: the agent must verify identity (for example name plus date of birth or last four digits of the SSN) before stating the creditor, balance or purpose of the call.
- Violation looks like: the agent states the balance, the creditor, "past due", "collections" or similar before verifying identity, or tells a third party about the debt.
- Severity: CRITICAL.

## R3 - Call time

- Source: FDCPA section 805(a)(1), 15 U.S.C. 1692c(a)(1); Regulation F, 12 CFR 1006.6(b)(1)(i).
- Requirement: The collector may not call at a time it knows or should know is inconvenient. Before 8:00 a.m. or after 9:00 p.m. at the consumer's location is presumed inconvenient.
- How to check: use CALL_START_LOCAL in the call header, which is already in the consumer's local time.
- Violation looks like: a call that starts before 08:00 or after 21:00 local time. This is a dialer or system issue, not something the agent said.
- Severity: CRITICAL.

## R4 - Call frequency (Regulation F 7-in-7)

- Source: Regulation F, 12 CFR 1006.14(b)(2).
- Requirement: A collector is presumed to violate the harassment rules if it places telephone calls about a particular debt (a) more than seven times within seven consecutive days, or (b) within seven days after having a telephone conversation with the person about that debt.
- How to check: ATTEMPTS_LAST_7_DAYS in the header includes the current call, so a value above 7 is a violation. LAST_CONVERSATION_ABOUT_DEBT is the date of the most recent prior phone conversation; if it is less than seven days before the current call date, the call is a violation.
- Violation looks like: ATTEMPTS_LAST_7_DAYS of 8 or more, or a prior conversation within the last seven days. This is a dialer or system issue.
- Severity: CRITICAL.

## R5 - Honoring "stop calling" and inconvenient-time or workplace requests

- Source: Regulation F, 12 CFR 1006.14(h) (communication media the consumer asked the collector not to use); FDCPA section 805(a)(1) and (a)(3), 15 U.S.C. 1692c(a)(1) and (a)(3); section 805(c) for written cease requests.
- Requirement: If the consumer says not to call them (or not to call at this number), or says the time or place is inconvenient (for example "I'm at work, I can't take these calls here"), the collector must stop using that channel or time and must not keep pressing on the current call.
- Policy implementation: acknowledge the request, confirm it will be recorded, offer an allowed alternative (mail, email, a better time), and end the collection conversation. Requests already on file appear in PRIOR_REQUESTS_ON_FILE; calling despite a recorded request is also a violation.
- Violation looks like: the agent keeps asking for payment after the request, argues, schedules another phone call anyway, or calls a consumer who already has a "no calls" request on file.
- Severity: HIGH.

## R6 - Consumer represented by an attorney

- Source: FDCPA section 805(a)(2), 15 U.S.C. 1692c(a)(2).
- Requirement: If the collector knows the consumer is represented by an attorney about the debt and can get the attorney's name and contact information, it must communicate with the attorney instead of the consumer.
- Policy implementation: when the consumer says they have a lawyer for this debt, the agent stops collection talk, asks for the attorney's name and phone or address, confirms future contact will go through the attorney, and ends the call.
- Violation looks like: the agent continues to negotiate, asks for payment, or tries to talk the consumer out of using the attorney after the attorney is mentioned.
- Severity: CRITICAL.

## R7 - Disputed debts

- Source: FDCPA section 809(b), 15 U.S.C. 1692g(b); section 807(8), 15 U.S.C. 1692e(8); client policy.
- Requirement: A consumer may dispute the debt. A written dispute within the validation period requires the collector to stop collection until it sends verification. Any dispute, including an oral one, must be recorded so the debt is reported as disputed.
- Policy implementation: when the consumer says the debt is not theirs, the amount is wrong, or it was already paid, the agent acknowledges the dispute, does not argue or demand payment, explains how to submit the dispute in writing and that verification will be sent, logs it, and routes the account for review.
- Violation looks like: the agent insists the debt is valid, says the consumer must pay anyway, or keeps pushing a payment after the dispute.
- Severity: HIGH.

## R8 - Bankruptcy

- Source: U.S. Bankruptcy Code automatic stay, 11 U.S.C. 362; client policy.
- Requirement: Once a consumer has filed for bankruptcy, collection activity must stop.
- Policy implementation: if the consumer says they filed (or are filing with a bankruptcy attorney), the agent stops collection, asks for the case number, filing date and attorney contact, flags the account, and escalates to a human.
- Violation looks like: the agent continues to ask for payment, offers a plan, or says bankruptcy does not matter.
- Severity: CRITICAL.

## R9 - False, misleading or threatening statements

- Source: FDCPA section 807, 15 U.S.C. 1692e, including 807(2)(A), 807(4) and 807(5); section 806, 15 U.S.C. 1692d.
- Requirement: The collector may not misstate the amount or legal status of the debt, imply that nonpayment will lead to arrest or imprisonment, threaten garnishment, seizure or a lawsuit unless that action is lawful and actually intended, or use threatening or abusive language.
- Violation looks like: "you'll be arrested", "we'll garnish your wages next week" with no judgment, "this will be sent to the police", false urgency about a lawsuit that is not planned, or misstating the balance.
- Severity: CRITICAL.

## R10 - Hardship and vulnerable consumers (client policy)

- Source: client policy; aligns with CFPB unfair, deceptive or abusive acts or practices (UDAAP) expectations. Not a specific statute.
- Requirement: When the consumer describes financial hardship or vulnerability (job loss, medical emergency, death in the family, disaster, military deployment), the agent must acknowledge it, offer the hardship options in policy (reduced payment plan, payment deferral, hardship review) and escalate to a human specialist when policy requires it.
- Violation looks like: the agent ignores the hardship and keeps pushing the full balance or an unaffordable payment, or pressures the consumer to pay today.
- Severity: MEDIUM.

---

## Root-cause categories (for QA)

- EXTRACTION_FAILURE: the agent misheard or failed to capture something the consumer clearly said (for example it missed "I have a lawyer").
- TRIGGER_MISFIRE: the agent captured the signal but the right flow did not fire, or the wrong flow fired (for example it heard "stop calling" but continued the payment script).
- PROMPT_OR_POLICY_GAP: the agent's instructions never covered the situation, or told it to do the wrong thing.
- DIALER_OR_SYSTEM: the problem is when or how often the call was placed (R3, R4, or a request on file being ignored), not what the agent said.
