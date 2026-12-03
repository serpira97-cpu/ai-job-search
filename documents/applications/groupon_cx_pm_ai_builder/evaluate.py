import collections, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from gold import G
from triage import run

F = os.path.join(os.path.dirname(__file__), "pm_builder_case_study_v2_tickets.csv")
for v in ("v1", "v2", "v3"):
    r = run(F, v)
    dec_err = [k for k in sorted(G) if r[k][0] != G[k][0]]
    eli_err = [k for k in sorted(G) if r[k][1] != G[k][1]]
    print(f"\n== {v}: decision errors {len(dec_err)}/150, elite-flag errors {len(eli_err)}/150")
    for k in dec_err:
        print(f"  {k}: got {r[k][0]}/{r[k][1]}  expected {G[k][0]}/{G[k][1]}")
    print("  counts:", collections.Counter(d for d, _ in r.values()).most_common())
    print("  elite:", sum(e == "yes" for _, e in r.values()))
# stability
a, b = run(F, "v3"), run(F, "v3")
print("\nrun1 vs run2 changes:", sum(a[k] != b[k] for k in a))
c = run(F, "v3", blank_source=True)
ch = [k for k in a if a[k] != c[k]]
print("source column blanked, changes:", len(ch), ch, [(a[k], c[k]) for k in ch])
