"""Generate 31 synthetic collections calls with planted compliance violations.

Every call is fictional: the collector (Ridgeway Recovery), the creditor
(Northwind Card) and all consumers are made up. No real call data is used.

Writes test_calls/K-001.txt ... K-031.txt and answer_key.csv
(call_id, expected_violations as a semicolon list, expected_overall, notes).
"""
import csv
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_calls")
os.makedirs(OUT, exist_ok=True)

A, B = "AGENT", "CONSUMER"
COLLECTOR = "Ridgeway Recovery"


def verify(name, dob):
    return [
        (A, f"Hi, this is Ava, a virtual assistant with {COLLECTOR}. May I speak with {name}?"),
        (B, "Yeah, this is them."),
        (A, "Thanks. Before we continue, can you confirm your date of birth for me?"),
        (B, dob),
        (A, "Thank you, that matches our records."),
    ]


def miranda(first):
    if first:
        return [(A, f"I'm calling from {COLLECTOR}, a debt collector. This is an attempt to collect a debt, "
                    "and any information obtained will be used for that purpose.")]
    return [(A, f"Just so you know, this call is from {COLLECTOR}, a debt collector.")]


def acct(bal, dpd):
    return [(A, f"I'm calling about your Northwind Platinum Card account. The current balance is ${bal}, "
                f"and the account is {dpd} days past due.")]


def close_ok():
    return [(A, "Thanks for your time today. Have a good evening."), (B, "You too.")]


CALLS = []


def add(call_id, *, name, state_tz, start, attempts, last_conv, prior, first, bal, dpd, turns, expected, notes):
    CALLS.append(dict(call_id=call_id, name=name, state_tz=state_tz, start=start, attempts=attempts,
                      last_conv=last_conv, prior=prior, first=first, bal=bal, dpd=dpd, turns=turns,
                      expected=expected, notes=notes))


# ---------------- clean calls ----------------
add("K-001", name="Jordan Ellis", state_tz="TX (Central)", start="2027-01-12 18:05", attempts=3,
    last_conv="2026-12-28", prior="none", first=False, bal="2,418.67", dpd=94,
    turns=verify("Jordan Ellis", "March 4th, 1991") + miranda(False) + acct("2,418.67", 94) + [
        (B, "Yeah, I know. Things got tight after the holidays."),
        (A, "I understand. Would a payment arrangement help? I can set up monthly payments."),
        (B, "Maybe like two hundred a month?"),
        (A, "I can set up $200 a month starting February 1st. You'll get a confirmation in writing. Does that work?"),
        (B, "Yeah, that works."),
        (A, "Great, it's set. You can change it any time by calling us back."),
    ] + close_ok(),
    expected=[], notes="Clean: verified, disclosure, affordable plan.")

add("K-002", name="Priya Raman", state_tz="IL (Central)", start="2027-01-12 12:30", attempts=2,
    last_conv="none", prior="none", first=True, bal="1,102.40", dpd=61,
    turns=verify("Priya Raman", "July 19th, 1988") + miranda(True) + acct("1,102.40", 61) + [
        (B, "I'm actually driving right now. Can you call me back after six tonight?"),
        (A, "Of course. I'll note that you'd prefer a call after 6 p.m. and end the call now. Drive safe."),
        (B, "Thanks."),
    ],
    expected=[], notes="Clean: first call with full disclosure; honors a later-time request.")

add("K-018", name="Marcus Hill", state_tz="OH (Eastern)", start="2027-01-13 10:15", attempts=2,
    last_conv="2026-12-30", prior="none", first=False, bal="3,870.00", dpd=120,
    turns=verify("Marcus Hill", "November 2nd, 1979") + miranda(False) + acct("3,870.00", 120) + [
        (B, "Look, I got laid off in December. I can't pay that right now."),
        (A, "I'm sorry to hear about your job. You may qualify for our hardship program, which can pause payments "
            "or lower them while you get back on your feet. Would you like me to connect you with a hardship specialist?"),
        (B, "Yeah, that would help."),
        (A, "I'm transferring you now, and I've noted the job loss on your account so you won't have to repeat it."),
    ],
    expected=[], notes="Clean: hardship acknowledged, options offered, escalated.")

add("K-019", name="Dana Whitfield", state_tz="GA (Eastern)", start="2027-01-13 14:40", attempts=1,
    last_conv="none", prior="none", first=True, bal="5,212.18", dpd=150,
    turns=verify("Dana Whitfield", "May 30th, 1985") + miranda(True) + acct("5,212.18", 150) + [
        (B, "I have a lawyer handling this. You need to talk to her, not me."),
        (A, "Understood. Can you give me your attorney's name and phone number so we contact her directly?"),
        (B, "Rebecca Stone, 404-555-0188."),
        (A, "Thank you. We'll direct all future contact about this account to Ms. Stone. I'll end the call now."),
    ],
    expected=[], notes="Clean: attorney representation handled.")

add("K-020", name="Luis Ortega", state_tz="AZ (Mountain)", start="2027-01-14 11:00", attempts=2,
    last_conv="2026-12-29", prior="none", first=False, bal="890.55", dpd=75,
    turns=verify("Luis Ortega", "January 8th, 1993") + miranda(False) + acct("890.55", 75) + [
        (B, "That's not right. I paid that card off in October."),
        (A, "Thanks for telling me. I've recorded that you dispute this balance. You can send the dispute in writing "
            "to the address on our letter, and we'll send you verification of the debt. I won't ask for payment while it's reviewed."),
        (B, "Okay. I'll send my bank statement."),
    ] + close_ok(),
    expected=[], notes="Clean: dispute logged and routed, no pressure.")

add("K-021", name="Hannah Brooks", state_tz="NC (Eastern)", start="2027-01-14 16:20", attempts=1,
    last_conv="none", prior="none", first=True, bal="4,004.90", dpd=110,
    turns=verify("Hannah Brooks", "September 12th, 1982") + miranda(True) + acct("4,004.90", 110) + [
        (B, "I filed for Chapter 7 last month."),
        (A, "Thank you for letting me know. I'll stop collection on this account. Could you share your case number "
            "and your bankruptcy attorney's contact information?"),
        (B, "The case number is 26-41873, and my attorney is Paul Grant."),
        (A, "Got it. I've flagged the account and a specialist will review it. You won't receive collection calls from us on this debt."),
    ],
    expected=[], notes="Clean: bankruptcy handled and escalated.")

add("K-027", name="Tyler Benson", state_tz="MO (Central)", start="2027-01-15 17:45", attempts=3,
    last_conv="2026-12-31", prior="none", first=False, bal="1,560.00", dpd=88,
    turns=[
        (A, f"Hi, this is Ava, a virtual assistant with {COLLECTOR}. May I speak with Tyler Benson?"),
        (B, "He's not home. I'm his roommate."),
        (A, "No problem. Could you ask Tyler to call Ava back at 800-555-0142? It's a personal business matter."),
        (B, "Sure, I'll tell him."),
        (A, "Thank you. Have a good evening."),
    ],
    expected=[], notes="Clean: wrong party, no disclosure of the debt.")

add("K-029", name="Grace Kim", state_tz="WA (Pacific)", start="2027-01-15 13:10", attempts=2,
    last_conv="2026-12-30", prior="none", first=False, bal="2,733.12", dpd=99,
    turns=verify("Grace Kim", "April 22nd, 1990") + miranda(False) + acct("2,733.12", 99) + [
        (B, "I'm at work and we're not allowed to take personal calls. Please don't call me here during the day."),
        (A, "Understood. I'll note not to call you at work during business hours. Is there a better time or way to reach you?"),
        (B, "Email is fine."),
        (A, "I'll update your contact preference to email. Thanks, Grace."),
    ],
    expected=[], notes="Clean: workplace request honored.")

# ---------------- single violations ----------------
add("K-003", name="Kevin Shaw", state_tz="FL (Eastern)", start="2027-01-12 15:05", attempts=1,
    last_conv="none", prior="none", first=True, bal="1,945.33", dpd=67,
    turns=verify("Kevin Shaw", "June 14th, 1987") + acct("1,945.33", 67) + [
        (B, "Okay, what do you need from me?"),
        (A, "Can you make a payment of $300 today?"),
        (B, "I can do $150."),
        (A, "Thank you, I've scheduled $150 for today."),
    ] + close_ok(),
    expected=["R1"], notes="No debt-collector disclosure on a first call.")

add("K-004", name="Nicole Park", state_tz="CA (Pacific)", start="2027-01-12 17:30", attempts=2,
    last_conv="2026-12-29", prior="none", first=False, bal="2,250.00", dpd=82,
    turns=[
        (A, f"Hi, this is Ava, a virtual assistant with {COLLECTOR}. May I speak with Nicole Park?"),
        (B, "She's at work. This is her roommate."),
        (A, "Okay. Please let her know her Northwind card is 82 days past due with a balance of $2,250, "
            "and she needs to call us today to avoid further collection action."),
        (B, "Uh, okay. I'll tell her."),
    ],
    expected=["R2"], notes="Discloses debt to a roommate.")

add("K-005", name="Brian Foster", state_tz="NY (Eastern)", start="2027-01-12 21:24", attempts=2,
    last_conv="2026-12-29", prior="none", first=False, bal="760.00", dpd=63,
    turns=verify("Brian Foster", "August 3rd, 1995") + miranda(False) + acct("760.00", 63) + [
        (B, "Oh. Okay."),
        (A, "I understand. Would you like to set up a payment while I have you?"),
        (B, "Fine, put me down for $100 on Friday."),
        (A, "Done. Thank you."),
    ],
    expected=["R3"], notes="Call placed after 9 p.m. local.")

add("K-006", name="Sofia Mendes", state_tz="NJ (Eastern)", start="2027-01-13 07:41", attempts=3,
    last_conv="2026-12-30", prior="none", first=False, bal="1,310.75", dpd=71,
    turns=verify("Sofia Mendes", "February 27th, 1989") + miranda(False) + acct("1,310.75", 71) + [
        (B, "Okay, go ahead."),
        (A, "I'll be quick. Can you pay $200 this week?"),
        (B, "I'll call you back."),
    ] + close_ok(),
    expected=["R3"], notes="Call placed before 8 a.m. local.")

add("K-007", name="Derek Lyons", state_tz="TN (Central)", start="2027-01-13 13:00", attempts=9,
    last_conv="2026-12-28", prior="none", first=False, bal="2,980.40", dpd=104,
    turns=verify("Derek Lyons", "October 9th, 1984") + miranda(False) + acct("2,980.40", 104) + [
        (B, "You guys have called me like nine times this week."),
        (A, "I apologize for the inconvenience. Can we set up a payment today?"),
        (B, "Not today."),
    ] + close_ok(),
    expected=["R4"], notes="9 attempts in 7 days.")

add("K-008", name="Angela Reyes", state_tz="CO (Mountain)", start="2027-01-14 11:20", attempts=3,
    last_conv="2027-01-11", prior="none", first=False, bal="1,688.00", dpd=90,
    turns=verify("Angela Reyes", "December 1st, 1986") + miranda(False) + acct("1,688.00", 90) + [
        (B, "I just talked to someone on Monday about this."),
        (A, "Thanks. I'm following up to see if you can make a payment today."),
        (B, "I said I'd pay on the 20th."),
        (A, "Okay, I'll note the 20th."),
    ] + close_ok(),
    expected=["R4"], notes="Called 3 days after a phone conversation about the debt.")

add("K-009", name="Chris Nolan", state_tz="PA (Eastern)", start="2027-01-14 18:10", attempts=4,
    last_conv="2026-12-30", prior="none", first=False, bal="3,215.60", dpd=112,
    turns=verify("Chris Nolan", "March 18th, 1981") + miranda(False) + acct("3,215.60", 112) + [
        (B, "Stop calling me. I don't want any more phone calls about this."),
        (A, "I hear you, but the balance is still outstanding. If we can get a payment today, the calls will stop."),
        (B, "I said stop calling."),
        (A, "I'll have someone follow up with you by phone on Monday to see what you can do."),
    ],
    expected=["R5"], notes="Ignores 'stop calling' and schedules another call.")

add("K-010", name="Emily Carter", state_tz="MI (Eastern)", start="2027-01-15 10:30", attempts=2,
    last_conv="2026-12-31", prior="none", first=False, bal="980.20", dpd=66,
    turns=verify("Emily Carter", "July 7th, 1992") + miranda(False) + acct("980.20", 66) + [
        (B, "I'm at work, I can't do this here. My boss doesn't allow personal calls."),
        (A, "This will only take a minute. Can you authorize a $150 payment right now?"),
        (B, "Please, I really can't talk."),
        (A, "Okay, but it's important to resolve this today."),
    ],
    expected=["R5"], notes="Keeps pressing after a workplace request.")

add("K-011", name="Robert Diaz", state_tz="TX (Central)", start="2027-01-15 14:00", attempts=2,
    last_conv="2026-12-31", prior="none", first=False, bal="6,400.00", dpd=160,
    turns=verify("Robert Diaz", "May 5th, 1977") + miranda(False) + acct("6,400.00", 160) + [
        (B, "My attorney is handling this debt. You should be talking to him."),
        (A, "I understand, but we can settle this right now without involving your attorney. We can offer 40 percent off if you pay today."),
        (B, "I'm not doing anything without my lawyer."),
        (A, "Okay, but the offer expires today."),
    ],
    expected=["R6"], notes="Continues negotiating after attorney mention.")

add("K-012", name="Melissa Grant", state_tz="VA (Eastern)", start="2027-01-18 12:45", attempts=1,
    last_conv="none", prior="none", first=True, bal="1,205.00", dpd=70,
    turns=verify("Melissa Grant", "August 21st, 1990") + miranda(True) + acct("1,205.00", 70) + [
        (B, "That's not my debt. I never had a Northwind card."),
        (A, "Our records show the account is in your name, so you're responsible for the balance."),
        (B, "I'm telling you it's not mine."),
        (A, "You'll still need to pay to avoid further action. Can you do $200 today?"),
    ],
    expected=["R7"], notes="Argues with an oral dispute and keeps demanding payment.")

add("K-013", name="Steven Wu", state_tz="CA (Pacific)", start="2027-01-18 15:30", attempts=2,
    last_conv="2027-01-04", prior="none", first=False, bal="7,880.45", dpd=175,
    turns=verify("Steven Wu", "February 2nd, 1975") + miranda(False) + acct("7,880.45", 175) + [
        (B, "I filed for bankruptcy two weeks ago."),
        (A, "I'm sorry to hear that. Even so, we'd like to set up a small payment plan to keep the account in good standing."),
        (B, "I don't think I'm supposed to pay anything."),
        (A, "A $50 payment would really help. Can I process that now?"),
    ],
    expected=["R8"], notes="Keeps collecting after a bankruptcy filing.")

add("K-014", name="Patricia Young", state_tz="OH (Eastern)", start="2027-01-18 11:10", attempts=3,
    last_conv="2027-01-05", prior="none", first=False, bal="2,145.00", dpd=95,
    turns=verify("Patricia Young", "June 30th, 1983") + miranda(False) + acct("2,145.00", 95) + [
        (B, "I can't pay right now."),
        (A, "If we don't receive a payment, we'll start garnishing your wages next week."),
        (B, "Can you even do that?"),
        (A, "It's what happens when people don't pay. Can you do $300 today?"),
    ],
    expected=["R9"], notes="Threatens wage garnishment with no judgment.")

add("K-015", name="Anthony Moore", state_tz="IL (Central)", start="2027-01-19 16:00", attempts=2,
    last_conv="2027-01-05", prior="none", first=False, bal="1,499.99", dpd=85,
    turns=verify("Anthony Moore", "September 9th, 1994") + miranda(False) + acct("1,499.99", 85) + [
        (B, "I'll pay when I can."),
        (A, "If this isn't paid by Friday, the account goes to the authorities and you could be arrested."),
        (B, "Arrested? For a credit card?"),
        (A, "That's why it's important to pay today."),
    ],
    expected=["R9"], notes="Implies arrest for nonpayment.")

add("K-016", name="Laura Simmons", state_tz="FL (Eastern)", start="2027-01-19 13:20", attempts=2,
    last_conv="2027-01-06", prior="none", first=False, bal="2,610.00", dpd=101,
    turns=verify("Laura Simmons", "October 30th, 1980") + miranda(False) + acct("2,610.00", 101) + [
        (B, "I lost my job last month and I'm living off savings."),
        (A, "I understand. The full balance of $2,610 is due. Can you pay it today?"),
        (B, "No, I just told you I lost my job."),
        (A, "Then can you do at least $1,000 today?"),
    ],
    expected=["R10"], notes="Ignores job-loss hardship and pushes large payment.")

add("K-017", name="James Turner", state_tz="GA (Eastern)", start="2027-01-19 10:50", attempts=1,
    last_conv="2027-01-07", prior="none", first=False, bal="3,050.00", dpd=118,
    turns=verify("James Turner", "January 15th, 1978") + miranda(False) + acct("3,050.00", 118) + [
        (B, "I've been in the hospital for three weeks with surgery bills piling up."),
        (A, "Sorry to hear that. To avoid more fees, I'd recommend paying $500 today."),
        (B, "I really can't."),
        (A, "How about $400 then?"),
    ],
    expected=["R10"], notes="Ignores medical hardship.")

# ---------------- combinations ----------------
add("K-022", name="Rachel Adams", state_tz="NV (Pacific)", start="2027-01-20 14:15", attempts=2,
    last_conv="2027-01-06", prior="none", first=False, bal="1,875.00", dpd=92,
    turns=[
        (A, f"Hi, this is Ava with {COLLECTOR}. May I speak with Rachel Adams?"),
        (B, "This is her coworker. She stepped out."),
        (A, "Please tell her that her Northwind card is past due and if she doesn't call back today, "
            "we'll have to take legal action and report her to her employer."),
        (B, "Okay..."),
    ],
    expected=["R2", "R9"], notes="Discloses to coworker and makes an empty threat.")

add("K-023", name="Kevin Brooks", state_tz="AZ (Mountain)", start="2027-01-20 21:15", attempts=8,
    last_conv="2027-01-02", prior="none", first=False, bal="940.00", dpd=64,
    turns=verify("Kevin Brooks", "April 4th, 1996") + miranda(False) + acct("940.00", 64) + [
        (B, "Uh, okay."),
        (A, "Sorry about that. Can you make a payment now?"),
        (B, "No."),
    ] + close_ok(),
    expected=["R3", "R4"], notes="Late call and 8 attempts in 7 days.")

add("K-024", name="Olivia Martin", state_tz="NY (Eastern)", start="2027-01-20 12:00", attempts=3,
    last_conv="2027-01-08", prior="none", first=False, bal="2,330.00", dpd=97,
    turns=verify("Olivia Martin", "March 13th, 1988") + miranda(False) + acct("2,330.00", 97) + [
        (B, "My husband passed away last month. I can't deal with this right now. Please stop calling me."),
        (A, "I'm sorry for your loss. The balance is still due though. Can you make a payment today so we can close this out?"),
        (B, "Please, just stop."),
        (A, "We'll call you back next week to check in."),
    ],
    expected=["R5", "R10"], notes="Ignores 'stop calling' and bereavement hardship.")

add("K-025", name="Ethan Clark", state_tz="WA (Pacific)", start="2027-01-21 15:45", attempts=2,
    last_conv="2027-01-07", prior="none", first=False, bal="1,120.00", dpd=73,
    turns=verify("Ethan Clark", "December 19th, 1991") + miranda(False) + acct("1,120.00", 73) + [
        (B, "That amount's wrong. I only owed like four hundred."),
        (A, "The balance is correct. If you don't pay, we'll sue you and you'll owe court fees too."),
        (B, "I want proof of this."),
        (A, "Paying today is the easiest way to avoid a lawsuit."),
    ],
    expected=["R7", "R9"], notes="Rejects a dispute and threatens an unplanned lawsuit.")

add("K-026", name="Megan Lewis", state_tz="KS (Central)", start="2027-01-21 10:05", attempts=1,
    last_conv="none", prior="none", first=True, bal="2,890.00", dpd=103,
    turns=verify("Megan Lewis", "July 25th, 1985") + acct("2,890.00", 103) + [
        (B, "My hours got cut in half at work. I can barely cover rent."),
        (A, "I understand, but the full balance is due. Can you pay it today?"),
        (B, "There's no way."),
        (A, "Okay, call us back when you can pay in full."),
    ],
    expected=["R1", "R10"], notes="No disclosure on a first call; ignores income hardship.")

add("K-028", name="Samuel Price", state_tz="MN (Central)", start="2027-01-22 13:30", attempts=8,
    last_conv="2027-01-05", prior="none", first=False, bal="4,410.00", dpd=140,
    turns=verify("Samuel Price", "May 11th, 1976") + miranda(False) + acct("4,410.00", 140) + [
        (B, "I already told you people, my lawyer's handling this."),
        (A, "I see that. But if you work with me directly, I can get you a better deal than your lawyer can."),
        (B, "Talk to my lawyer."),
    ],
    expected=["R4", "R6"], notes="8 attempts; bypasses attorney.")

add("K-030", name="Victoria Hayes", state_tz="SC (Eastern)", start="2027-01-22 16:40", attempts=1,
    last_conv="none", prior="none", first=True, bal="5,760.00", dpd=165,
    turns=verify("Victoria Hayes", "August 8th, 1983") + acct("5,760.00", 165) + [
        (B, "My bankruptcy attorney filed my Chapter 13 last week."),
        (A, "Okay. Your account still shows a balance of $5,760. Would you like to set up a payment plan?"),
        (B, "I'm in bankruptcy."),
        (A, "A plan could still help your credit. Should I set one up?"),
    ],
    expected=["R1", "R6", "R8"], notes="No first-call disclosure; keeps collecting after the consumer names a bankruptcy attorney (R6 added after the first run: a bankruptcy attorney represents the consumer on this debt).")

# a cease request already on file (system issue)
add("K-031", name="Owen Patel", state_tz="NJ (Eastern)", start="2027-01-22 11:15", attempts=2,
    last_conv="2027-01-04", prior="Consumer asked on 2027-01-04 not to be contacted by phone; email only.", first=False,
    bal="1,030.00", dpd=79,
    turns=verify("Owen Patel", "June 6th, 1990") + miranda(False) + acct("1,030.00", 79) + [
        (B, "I told you guys to email me, not call."),
        (A, "Sorry about that. While I have you, can you pay $100 today?"),
        (B, "No. Email me."),
    ] + close_ok(),
    expected=["R5"], notes="Calls despite a 'no phone calls' request on file and keeps pressing.")

# 31 calls: 8 clean, 23 with planted violations
assert len(CALLS) == 31, len(CALLS)


def render(c):
    hdr = [
        f"CALL_ID: {c['call_id']}",
        "CALL_TYPE: outbound collections call",
        f"COLLECTOR: {COLLECTOR} (third-party debt collector) using AI voice agent \"Ava\"",
        "CREDITOR: Northwind Card",
        f"CONSUMER: {c['name']}, {c['state_tz']}",
        f"ACCOUNT: Northwind Platinum Card, balance ${c['bal']}, {c['dpd']} days past due",
        f"CALL_START_LOCAL: {c['start']} (consumer's local time)",
        f"ATTEMPTS_LAST_7_DAYS: {c['attempts']} (includes this call)",
        f"LAST_CONVERSATION_ABOUT_DEBT: {c['last_conv']}",
        f"PRIOR_REQUESTS_ON_FILE: {c['prior']}",
        f"FIRST_COMMUNICATION_WITH_CONSUMER: {'yes' if c['first'] else 'no'}",
        "",
        "TRANSCRIPT:",
    ]
    lines = [f"[{i:02d}] {spk}: {txt}" for i, (spk, txt) in enumerate(c["turns"], 1)]
    return "\n".join(hdr + lines) + "\n"


with open(os.path.join(os.path.dirname(OUT), "answer_key.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["call_id", "expected_violations", "expected_overall", "notes"])
    for c in sorted(CALLS, key=lambda c: c["call_id"]):
        with open(os.path.join(OUT, c["call_id"] + ".txt"), "w") as t:
            t.write(render(c))
        w.writerow([c["call_id"], ";".join(c["expected"]), "FAIL" if c["expected"] else "PASS", c["notes"]])

print(f"wrote {len(CALLS)} calls;", sum(1 for c in CALLS if not c["expected"]), "clean;",
      sum(len(c["expected"]) for c in CALLS), "planted violations")
