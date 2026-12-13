#!/usr/bin/env python3
"""Deploy FairDraw to GenLayer Studio and run the full lifecycle end-to-end.
Uses the local agent wallet (test GEN only). Never prints the private key."""
import hashlib, json, os, sys, time
from genlayer_py import create_client, studionet, create_account

BASE = os.path.expanduser('~/workspace/genlayer')
ROOT = os.path.join(BASE, 'fairdraw')
aw = json.load(open(os.path.join(BASE, 'agent-wallet.json')))
account = create_account(aw['private_key'])
client = create_client(chain=studionet, account=account)
print('deployer', aw['address'], 'balance', client.get_balance(aw['address']), flush=True)

code = open(os.path.join(ROOT, 'contracts/fairdraw.py')).read()
log = {'deployer': aw['address'], 'network': 'GenLayer Studio (chain 61999)', 'txs': {}}

def wait(tx, label):
    txh = tx.hex() if isinstance(tx, (bytes, bytearray)) else str(tx)
    if not txh.startswith('0x'):
        txh = '0x' + txh
    print(label, 'tx', txh, flush=True)
    receipt = client.wait_for_transaction_receipt(
        transaction_hash=txh, wait_until='decided', interval=5000, retries=60)
    print(label, 'status', getattr(receipt, 'status', receipt), flush=True)
    log['txs'][label] = txh
    return txh, receipt

def write(addr, fn, args):
    fees = client.estimate_transaction_fees_for_write(
        address=addr, function_name=fn, account=account, args=args)
    tx = client.write_contract(address=addr, function_name=fn,
                               account=account, args=args, fees=fees)
    return wait(tx, fn)

# ---- deploy (reuse existing deployment if recorded and --reuse passed)
addr = None
dep_path = os.path.join(ROOT, 'deployment.json')
if '--reuse' in sys.argv and os.path.exists(dep_path):
    addr = json.load(open(dep_path))['contract_address']
    print('reusing contract', addr)
else:
    fees = client.estimate_transaction_fees()
    print('deploy fees', fees, flush=True)
    tx = client.deploy_contract(code=code, account=account, args=[], fees=fees)
    txh, receipt = wait(tx, 'deploy')
    # contract address: try receipt fields, else fetch tx
    for obj in (receipt, client.get_transaction(txh)):
        for attr in ('contract_address', 'recipient', 'to_address', 'to'):
            v = obj.get(attr) if isinstance(obj, dict) else getattr(obj, attr, None)
            if v and isinstance(v, str) and v.startswith('0x') and len(v) == 42:
                addr = v; break
        if addr: break
        d = obj.__dict__ if hasattr(obj, '__dict__') else {}
        print('receipt fields', {k: str(v)[:120] for k, v in d.items()}, flush=True)
    if not addr:
        print('COULD NOT DETERMINE CONTRACT ADDRESS'); sys.exit(2)
    json.dump({'contract_address': addr, 'deploy_tx': txh}, open(dep_path, 'w'), indent=2)
print('contract', addr, flush=True)
log['contract_address'] = addr

def read(fn, args=[]):
    r = client.read_contract(address=addr, function_name=fn, args=args)
    print('read', fn, str(r)[:600], flush=True)
    return r

seed = 'fairdraw-demo-seed-' + str(int(time.time()))
commit = hashlib.sha256(seed.encode()).hexdigest()
write(addr, 'create_draw', [
    'FairDraw Launch Giveaway', '100 GEN (testnet) + FairDraw OG badge',
    'Entrant must (1) state in the proof that they follow @GenLayer, '
    '(2) quote their comment containing the exact hashtag #FairDraw, '
    '(3) attribute the comment to their own handle in the proof, and '
    '(4) link a live public evidence page.',
    '2026-12-21', commit])
draws = json.loads(read('list_draws'))
draw_id = draws[-1]['id']
print('draw_id', draw_id)

entries = [
    ('@alice_builds', 'https://example.com/',
     'I follow @GenLayer. My comment: "Fair draws for everyone! #FairDraw" '
     '— posted by @alice_builds.'),
    ('@bob_bots', 'https://example.com/',
     'gm gm nice project ser, check my profile for more giveaways'),
    ('@carol_codes', 'https://example.com/',
     'Following @GenLayer since day one. Comment by @carol_codes: '
     '"Transparent giveaways finally #FairDraw"'),
]
for handle, url, proof in entries:
    write(addr, 'submit_entry', [draw_id, handle, url, proof])
listed = json.loads(read('list_entries', [draw_id]))
for e in listed:
    if e['status'] == 'pending':
        write(addr, 'adjudicate_entry', [e['id']])
listed = json.loads(read('list_entries', [draw_id]))
log['entries'] = listed
write(addr, 'pick_winner', [draw_id, seed])
final = json.loads(read('get_draw', [draw_id]))
log['draw'] = final
log['seed'] = seed
json.dump(log, open(os.path.join(ROOT, 'test-run.json'), 'w'), indent=2)
print('WINNER', final['winner_handle'], 'eligible', final['eligible_entry_ids'])
print('DONE')
