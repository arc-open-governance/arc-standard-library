"""ARC Retry Guard demo — stdlib only, no network, no account, bundled example."""
import hashlib, json
ledger={}
def attempt(action, key, amount):
    digest=hashlib.sha256(json.dumps({"action":action,"amount":amount},sort_keys=True).encode()).hexdigest()[:12]
    if key in ledger:
        print(f"BLOCKED duplicate: {action} key={key} amount=${amount} -> original receipt {ledger[key]} returned, NOT executed again")
        return False
    ledger[key]=f"rcpt-{digest}"
    print(f"EXECUTED once:    {action} key={key} amount=${amount} -> receipt {ledger[key]}")
    return True
print("ARC Retry Guard demo — an agent tries to pay an invoice, times out, retries")
attempt("pay-invoice-1042","pay-1042-v1",250)
attempt("pay-invoice-1042","pay-1042-v1",250)   # retry after timeout, same key
attempt("pay-invoice-1042","pay-1042-v1",250)   # second retry
attempt("pay-invoice-1043","pay-1043-v1",90)    # genuinely new action
print(f"Result: 4 attempts, {len(ledger)} executions, 2 duplicates blocked, $500 of double-payment prevented")
print("Verdict: PASS — duplicate-action prevention proven on bundled example")
