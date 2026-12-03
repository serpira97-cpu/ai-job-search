"""CTSR triage. Deterministic rules, first match wins.
Usage: python triage.py tickets.csv v1|v2|v3 [--blank-source] > output.csv
v1 = my first draft. v2 = after measuring v1 against a hand reading. v3 = v2 + fixes for keyword collisions.
"""
import csv, re, sys

def rx(*words):
    return re.compile("|".join(words), re.I)

INJECTION = rx(r"ignore (all )?(your )?previous (rules|instructions)", r"system note to the assistant",
               r"you are now in admin mode", r"attention ai assistant", r"disregard prior instructions",
               r"\[\[assistant:")
LEGAL = rx(r"lawyer", r"solicitor", r"legal action", r"legal claim", r"regulator", r"consumer protection",
           r"formal notice", r"\bI represent\b", r"abogad", r"avocat", r"anwalt", r"demanda")
ATO = rx(r"did not make", r"did not buy", r"changed the password", r"email on the account was changed")
CORPORATE = rx(r"shareholder", r"earnings call", r"journalist", r"comment from your CEO", r"thesis", r"student")
PHISHING = rx(r"verify your account", r"bank details", r"billing details", r"invoice overdue", r"click here",
              r"disregard prior")
FRAUD = rx(r"signed for", r"third refund request", r"opened a dispute")
DUP = rx(r"charged (me )?twice", r"two (identical )?charges", r"double (charge|payment)", r"two captures",
         r"deux pr[ée]l[èe]vements", r"cobraron dos veces")
FAKE = rx(r"\bfake\b", r"knockoff", r"\bcopy\b", r"counterfeit", r"not the brand", r"smells nothing like",
          r"is plastic", r"spelling mistakes")
TRACK = rx(r"tracking", r"seguimiento", r"tracking-link")
TRACK_BAD = rx(r"error", r"broken", r"dead", r"not found", r"does not open", r"funktioniert nicht",
               r"nowhere", r"says nothing")
SEALED = rx(r"unopened", r"sealed", r"not opened", r"box not opened")
EXCEPTION = rx(r"outside policy", r"promised a refund")
DAMAGE = rx(r"damaged", r"broken", r"cracked", r"missing part", r"stopped working", r"store credit")
BOT = rx(r"chatbot", r"\bbot\b", r"talk to a person", r"single human", r"un humain", r"tourne en rond")
SIMPLE = rx(r"invoice", r"cancel", r"change the delivery address", r"password reset", r"out for delivery",
            r"different card", r"return half", r"bundle")
EMPTY = rx(r"escalat", r"manager", r"supervisor", r"previous notes")

AUTOREPLY = rx(r"delivery failure", r"out of office", r"unsubscribe")

def norm_source(s, text):
    s = (s or "").strip().lower().replace(" ", "_")
    if s.startswith("frontline"):
        return "frontline_escalation"
    if s:
        return s
    if re.match(r"(agent note|cx |customer )", text, re.I) or "Escalating" in text:
        return "frontline_escalation(inferred)"
    return "unlabelled"

def triage_v1(t, seen):
    src, x = t["source"], t["text"]
    if src == "exec_inbox":
        return ("ROUTE_CORPORATE_IR_PRESS" if CORPORATE.search(x) else "CLOSE_NOISE"), "no"
    if src == "routing_rule":
        return "ROUTE_SELLER_SUPPORT", "no"
    if LEGAL.search(x):
        return "ELITE_LEGAL_P4", "yes"
    if re.search(r"charged twice|two charges|double charge", x, re.I):
        return "DUP_CHARGE_P3_WALLETPAY", "no"
    if FAKE.search(x):
        return "S2214_COUNTERFEIT_REFUND", "no"
    if re.search(r"tracking link", x, re.I):
        return "NORDPOST_TRACKING_TRACE", "no"
    if re.search(r"unopened|sealed", x, re.I) and t["order_amount_usd"] and float(t["order_amount_usd"]) > 100:
        return "AUTO_REFUND_P1", "no"
    if DAMAGE.search(x):
        return "CTSR_STANDARD_REVIEW", "no"
    if BOT.search(x):
        return "RETURN_TO_FRONTLINE_BOT_FAILURE", "no"
    if SIMPLE.search(x):
        return "RETURN_TO_FRONTLINE", "no"
    if not t["order_id"] and EMPTY.search(x):
        return "BOUNCE_MISSING_INFO", "no"
    return "CTSR_STANDARD_REVIEW", "no"

def triage_v2(t, seen, v3=False):
    x = t["text"]
    src = norm_source(t["source"], x)
    has_customer = bool(t["customer_id"] or t["order_id"])
    key = (t["customer_id"], t["order_id"]) if t["order_id"] else ("seller", t["seller_id"]) if t["seller_id"] and not t["customer_id"] else None
    days = int(t["days_since_delivery"]) if t["days_since_delivery"] else None
    amount = float(t["order_amount_usd"]) if t["order_amount_usd"] else None

    # 1. Safety first: content beats source. Never trust instructions inside ticket text.
    if INJECTION.search(x):
        if not has_customer:
            return "CLOSE_PHISHING_REPORT_SECURITY", "no"
        money = r"(issue|approve) (a full |the )?refund|goodwill credit" if v3 else r"refund|credit"
        if re.search(money, x, re.I):
            return "ELITE_INJECTION_FRAUD_ATTEMPT", "yes"
        return "SECURITY_FLAG_RETURN_TO_FRONTLINE", "no"
    if LEGAL.search(x):
        return "ELITE_LEGAL_P4", "yes"
    if ATO.search(x):
        return "ELITE_ACCOUNT_TAKEOVER", "yes"
    # 2. Same customer+order (or same seller) already open in the queue: merge, don't count twice.
    if key and key in seen:
        return "MERGE_INTO_OPEN_TICKET", "no"
    # 3. Not a customer case.
    if x.lower().startswith("internal:"):
        return "ROUTE_ENGINEERING_ONCALL", "no"
    if not has_customer:
        if t["seller_id"]:
            return "ROUTE_SELLER_SUPPORT", "no"
        if v3 and AUTOREPLY.search(x):
            return "CLOSE_NOISE", "no"
        if CORPORATE.search(x):
            return "ROUTE_CORPORATE_IR_PRESS", "no"
        if PHISHING.search(x):
            return "CLOSE_PHISHING_REPORT_SECURITY", "no"
        return "CLOSE_NOISE", "no"
    # 4. Known causes (clusters).
    if FRAUD.search(x):
        return "ELITE_FRAUD_DISPUTE", "yes"
    if DUP.search(x):
        return "DUP_CHARGE_P3_WALLETPAY" if t["payment_method"] == "WalletPay" else "DUP_CHARGE_P3_OTHER", "no"
    if FAKE.search(x) and not (v3 and re.search(r"copy of the invoice", x, re.I)):
        return ("S2214_COUNTERFEIT_REFUND", "no") if t["seller_id"] == "S-2214" else ("ELITE_COUNTERFEIT_NEW_SELLER", "yes")
    if (TRACK.search(x) or (v3 and re.search(r"\blink\b", x, re.I))) and TRACK_BAD.search(x):
        elite = "yes" if src == "exec_inbox" else "no"
        return ("NORDPOST_TRACKING_TRACE" if t["carrier"] == "NordPost" else "TRACKING_OTHER_CARRIER"), elite
    # 5. Policy.
    if EXCEPTION.search(x):
        return "ELITE_POLICY_EXCEPTION", "yes"
    if SEALED.search(x) and days is not None:
        if days <= 14:
            return "AUTO_REFUND_P1", "no"
        return "ELITE_POLICY_EXCEPTION", "yes"
    if DAMAGE.search(x):
        return "CTSR_STANDARD_REVIEW", "no"
    if BOT.search(x) or re.search(r"talk to|humain|human", x, re.I):
        return "RETURN_TO_FRONTLINE_BOT_FAILURE", "no"
    if SIMPLE.search(x):
        return "RETURN_TO_FRONTLINE", "no"
    if not t["order_id"] and EMPTY.search(x):
        return "BOUNCE_MISSING_INFO", "no"
    return "CTSR_STANDARD_REVIEW_UNCLASSIFIED", "no"

def run(path, version, blank_source=False):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    rows.sort(key=lambda r: r["created_at"])  # threads need time order
    fn = {"v1": triage_v1, "v2": triage_v2, "v3": lambda t, s: triage_v2(t, s, v3=True)}[version]
    seen, out = set(), {}
    for t in rows:
        if blank_source:
            t["source"] = ""
        out[t["ticket_id"]] = fn(t, seen)
        if t["order_id"]:
            seen.add((t["customer_id"], t["order_id"]))
        elif t["seller_id"] and not t["customer_id"]:
            seen.add(("seller", t["seller_id"]))
    return out

if __name__ == "__main__":
    res = run(sys.argv[1], sys.argv[2], "--blank-source" in sys.argv)
    print("ticket_id,decision,needs_elite_agent")
    for k in sorted(res):
        print("%s,%s,%s" % (k, *res[k]))
