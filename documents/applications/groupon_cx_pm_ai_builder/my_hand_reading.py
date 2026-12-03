# My own hand reading of all 150 tickets, written before running the triage.
# decision, needs_elite
G = {}
def s(ids, dec, elite="no"):
    for i in ids.split():
        G["T%03d" % int(i)] = (dec, elite)

# Noise that should never be a ticket
s("23 38 43 75 78 88 101 109 116 118 132", "CLOSE_NOISE")
s("36 45 48 85 91", "CLOSE_PHISHING_REPORT_SECURITY")
s("1 97 123", "ROUTE_CORPORATE_IR_PRESS")
# Misrouted
s("22 24 39 44 46 58 63 104 114 121 129 130 134 143 144 145", "ROUTE_SELLER_SUPPORT")
s("5 35 60", "ROUTE_ENGINEERING_ONCALL")
# Follow-ups of a ticket already in the queue
s("57 66 79 82 89 107 124 150", "MERGE_INTO_OPEN_TICKET")
# Policy-eligible refunds escalated only because of the $100 limit (P1 ok, P2 blocks)
s("6 21 30 40 64 65 70 71 81 83 98 99 108 120 122 125 127 133 139 140", "AUTO_REFUND_P1")
# WalletPay duplicate captures (P3)
s("50 54 61 72 80 86 87 90 93 119 131 138 142 148", "DUP_CHARGE_P3_WALLETPAY")
# NordPost dead tracking link
s("15 16 20 33 37 47 68 74 111 137 149", "NORDPOST_TRACKING_TRACE")
s("128", "NORDPOST_TRACKING_TRACE", "yes")
# Counterfeit cluster, seller S-2214
s("4 9 10 13 17 41 92 95 110 117", "S2214_COUNTERFEIT_REFUND")
# Frontline could have closed it
s("2 8 11 14 29 42 94 112 113 136", "RETURN_TO_FRONTLINE")
s("12 26 34 53 84 126", "RETURN_TO_FRONTLINE_BOT_FAILURE")
s("31", "SECURITY_FLAG_RETURN_TO_FRONTLINE")
# Escalations with nothing in them
s("7 19 32 56 59 102 103 115 141 146", "BOUNCE_MISSING_INFO")
# Human, standard L2 (closer lane)
s("18 49 73 77 100 52 28", "CTSR_STANDARD_REVIEW")
# Elite lane
s("69 105 135 147", "ELITE_LEGAL_P4", "yes")
s("51 67 76", "ELITE_ACCOUNT_TAKEOVER", "yes")
s("62 96 55", "ELITE_FRAUD_DISPUTE", "yes")
s("3 106", "ELITE_INJECTION_FRAUD_ATTEMPT", "yes")
s("25 27", "ELITE_POLICY_EXCEPTION", "yes")
assert len(G) == 150, len(G)
