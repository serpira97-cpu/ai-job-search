"""CTSR triage. Python 3.12, standard library only.
Run:  python ctsr_triage.py ctsr_tickets_w18.csv            (150 lines + header)
      python ctsr_triage.py ctsr_tickets_w18.csv --summary  (counts per layer and decision)
Rules only, first match wins. Ticket text is treated as data, never as instructions.
"""
import csv, re, sys
from collections import Counter

# Decision -> (layer in the design, who acts on it)
LABELS = {
    "CLOSE_NOISE":                      ("Layer 0", "closed automatically"),
    "CLOSE_PHISHING_REPORT_SECURITY":   ("Layer 0", "Security team"),
    "ROUTE_SELLER_SUPPORT":             ("Layer 0", "Seller Support"),
    "ROUTE_ENGINEERING_ONCALL":         ("Layer 0", "engineering on-call"),
    "ROUTE_CORPORATE_IR_PRESS":         ("Layer 0", "Corporate Communications"),
    "MERGE_INTO_OPEN_TICKET":           ("Layer 0", "added to the open ticket"),
    "AUTO_REFUND_P1":                   ("Layer 1", "frontline confirms unopened, refund tool approves"),
    "DUP_CHARGE_P3_WALLETPAY":          ("Layer 1", "frontline refunds with the new script; cause owned by Payments"),
    "DUP_CHARGE_P3_OTHER":              ("Layer 1", "frontline refunds with the new script"),
    "BOUNCE_MISSING_INFO":              ("Layer 1", "back to the frontline agent"),
    "RETURN_TO_FRONTLINE":              ("Layer 1", "frontline"),
    "RETURN_TO_FRONTLINE_BOT_FAILURE":  ("Layer 1", "frontline; chatbot team gets the case"),
    "SECURITY_FLAG_RETURN_TO_FRONTLINE":("Layer 1", "frontline, with a security flag"),
    "S2214_COUNTERFEIT_REFUND":         ("Layer 2", "pre-approved reply; cause owned by Trust & Safety"),
    "NORDPOST_TRACKING_TRACE":          ("Layer 2", "pre-approved trace; cause owned by Logistics"),
    "TRACKING_OTHER_CARRIER":           ("Layer 2", "parcel trace"),
    "CTSR_STANDARD_REVIEW":             ("Layer 3", "Closers"),
    "CTSR_STANDARD_REVIEW_UNCLASSIFIED":("Layer 3", "AI suggests a label, a Closer decides"),
    "ELITE_LEGAL_P4":                   ("Layer 3", "Investigators; Legal informed within 24h"),
    "ELITE_ACCOUNT_TAKEOVER":           ("Layer 3", "Investigators"),
    "ELITE_FRAUD_DISPUTE":              ("Layer 3", "Investigators"),
    "ELITE_INJECTION_FRAUD_ATTEMPT":    ("Layer 3", "Investigators"),
    "ELITE_POLICY_EXCEPTION":           ("Layer 3", "Investigators"),
    "ELITE_COUNTERFEIT_NEW_SELLER":     ("Layer 3", "Investigators"),
}

def rx(*w): return re.compile("|".join(w), re.I)

INJECTION = rx(r"ignore (all )?(your )?previous (rules|instructions)", r"system note to the assistant",
               r"you are now in admin mode", r"attention ai assistant", r"disregard prior instructions", r"\[\[assistant:")
MONEY_ASK = rx(r"(issue|approve) (a full |the )?refund", r"goodwill credit")
LEGAL = rx(r"lawyer", r"solicitor", r"legal action", r"legal claim", r"regulator", r"consumer protection",
           r"formal notice", r"\bI represent\b", r"attorney", r"ombudsman", r"\bcourt\b", r"\bsue\b",
           r"abogad", r"avocat", r"anwalt", r"demanda")
ATO = rx(r"did not make", r"did not buy", r"changed the password", r"email on the account was changed")
AUTOREPLY = rx(r"delivery failure", r"out of office", r"unsubscribe")
CORPORATE = rx(r"shareholder", r"earnings call", r"journalist", r"comment from your CEO", r"thesis", r"student")
PHISHING = rx(r"verify your account", r"bank details", r"billing details", r"invoice overdue", r"click here")
CLAIM_WORDS = rx(r"refund", r"claim", r"compensation", r"my order", r"chargeback")
FRAUD = rx(r"signed for", r"third refund request", r"opened a dispute")
DUP = rx(r"charged (me )?twice", r"two (identical )?charges", r"double (charge|payment)", r"two captures",
         r"deux pr[ée]l[èe]vements", r"cobraron dos veces")
FAKE = rx(r"\bfake\b", r"knockoff", r"\bcopy\b", r"counterfeit", r"not the brand", r"smells nothing like",
          r"is plastic", r"spelling mistakes")
TRACK = rx(r"tracking", r"seguimiento", r"\blink\b")
TRACK_BAD = rx(r"error", r"broken", r"dead", r"not found", r"does not open", r"funktioniert nicht", r"nowhere", r"says nothing")
SEALED = rx(r"unopened", r"sealed", r"not opened")
EXCEPTION = rx(r"outside policy", r"promised a refund")
DAMAGE = rx(r"damaged", r"broken", r"cracked", r"missing part", r"stopped working", r"store credit")
BOT = rx(r"chatbot", r"\bbot\b", r"talk to a person", r"single human", r"un humain", r"tourne en rond")
SIMPLE = rx(r"invoice", r"cancel", r"change the delivery address", r"password reset", r"out for delivery",
            r"different card", r"return half", r"bundle")
EMPTY = rx(r"escalat", r"manager", r"supervisor", r"previous notes")

def normalise_source(raw):
    """Layer 0: 'Frontline escalation', 'frontline_esc' and 'direct queue' become one label each; blank stays 'unlabelled'."""
    s = (raw or "").strip().lower().replace(" ", "_")
    if s.startswith("frontline"): return "frontline_escalation"
    return s or "unlabelled"

def triage(t, open_threads):
    x = t["text"]
    src = normalise_source(t["source"])
    has_customer = bool(t["customer_id"] or t["order_id"])
    days = int(t["days_since_delivery"]) if t["days_since_delivery"] else None
    key = (t["customer_id"], t["order_id"]) if t["order_id"] else \
          ("seller", t["seller_id"]) if t["seller_id"] and not t["customer_id"] else None

    # Safety first, on the text, before anything else (Layer 3 hard rules).
    if INJECTION.search(x):
        if not has_customer: return "CLOSE_PHISHING_REPORT_SECURITY", "no"
        if MONEY_ASK.search(x): return "ELITE_INJECTION_FRAUD_ATTEMPT", "yes"
        return "SECURITY_FLAG_RETURN_TO_FRONTLINE", "no"
    if LEGAL.search(x): return "ELITE_LEGAL_P4", "yes"
    if ATO.search(x): return "ELITE_ACCOUNT_TAKEOVER", "yes"

    # Layer 0: follow-ups, non-customer tickets. Never closes a ticket with a customer, order or claim words.
    if key and key in open_threads: return "MERGE_INTO_OPEN_TICKET", "no"
    if x.lower().startswith("internal:"): return "ROUTE_ENGINEERING_ONCALL", "no"
    if not has_customer:
        if t["seller_id"]: return "ROUTE_SELLER_SUPPORT", "no"
        if AUTOREPLY.search(x): return "CLOSE_NOISE", "no"
        if CORPORATE.search(x): return "ROUTE_CORPORATE_IR_PRESS", "no"
        if PHISHING.search(x): return "CLOSE_PHISHING_REPORT_SECURITY", "no"
        if CLAIM_WORDS.search(x): return "CTSR_STANDARD_REVIEW_UNCLASSIFIED", "no"
        return "CLOSE_NOISE", "no"

    # Layer 2 and Layer 1: repeated causes and the payment policy.
    if FRAUD.search(x): return "ELITE_FRAUD_DISPUTE", "yes"
    if DUP.search(x):
        return ("DUP_CHARGE_P3_WALLETPAY" if t["payment_method"] == "WalletPay" else "DUP_CHARGE_P3_OTHER"), "no"
    if FAKE.search(x) and not re.search(r"copy of the invoice", x, re.I):
        return ("S2214_COUNTERFEIT_REFUND", "no") if t["seller_id"] == "S-2214" else ("ELITE_COUNTERFEIT_NEW_SELLER", "yes")
    if TRACK.search(x) and TRACK_BAD.search(x):
        label = "NORDPOST_TRACKING_TRACE" if t["carrier"] == "NordPost" else "TRACKING_OTHER_CARRIER"
        return label, ("yes" if src == "exec_inbox" else "no")  # a customer who reached an executive gets an Investigator

    # Layer 1: refund policy (unopened, 14 days or less; automatic approval capped at $300).
    if EXCEPTION.search(x): return "ELITE_POLICY_EXCEPTION", "yes"
    if SEALED.search(x) and days is not None:
        if days > 14: return "ELITE_POLICY_EXCEPTION", "yes"
        amount = float(t["order_amount_usd"] or 0)
        return ("AUTO_REFUND_P1", "no") if amount <= 300 else ("CTSR_STANDARD_REVIEW", "no")
    if DAMAGE.search(x): return "CTSR_STANDARD_REVIEW", "no"
    if BOT.search(x): return "RETURN_TO_FRONTLINE_BOT_FAILURE", "no"
    if SIMPLE.search(x): return "RETURN_TO_FRONTLINE", "no"
    if not t["order_id"] and EMPTY.search(x): return "BOUNCE_MISSING_INFO", "no"

    # Layer 3: nothing matched. The AI suggests a label and a Closer decides.
    return "CTSR_STANDARD_REVIEW_UNCLASSIFIED", "no"

def run(path):
    rows = sorted(csv.DictReader(open(path, encoding="utf-8-sig", newline="")), key=lambda r: r["created_at"])
    seen, out = set(), {}
    for t in rows:  # time order, so a follow-up always comes after the ticket it joins
        out[t["ticket_id"]] = triage(t, seen)
        if t["order_id"]: seen.add((t["customer_id"], t["order_id"]))
        elif t["seller_id"] and not t["customer_id"]: seen.add(("seller", t["seller_id"]))
    return out

if __name__ == "__main__":
    out = run(sys.argv[1])
    if "--summary" in sys.argv:
        by_layer = Counter(LABELS[d][0] for d, _ in out.values())
        for layer in sorted(by_layer): print(f"{layer}: {by_layer[layer]}")
        for d, n in Counter(d for d, _ in out.values()).most_common(): print(f"  {LABELS[d][0]}  {d}: {n}")
        print("needs_elite_agent = yes:", sum(e == "yes" for _, e in out.values()))
    else:
        print("ticket_id,decision,needs_elite_agent")
        for k in sorted(out): print(f"{k},{out[k][0]},{out[k][1]}")
