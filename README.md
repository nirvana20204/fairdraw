# FairDraw

**Live demo:** https://nirvana20204.github.io/fairdraw/ · **Demo video (45s):** https://github.com/nirvana20204/fairdraw/blob/main/assets/demo-45s.mp4 · **Contract (GenLayer Studio):** `0x14416EfcfDDcF687341A540bA0FEEB5148424093` — AI-verified giveaways on GenLayer

![FairDraw cover](assets/cover.png)

**Giveaways where the host can't cheat.** FairDraw is a GenLayer Intelligent
Contract that adjudicates social-media giveaway entries with validator-run
LLMs and picks the winner from a seed committed before entries opened.

- **Live contract (GenLayer Studio, chain 61999):**
  `0x14416EfcfDDcF687341A540bA0FEEB5148424093`
  ([explorer](https://explorer-studio.genlayer.com/address/0x14416EfcfDDcF687341A540bA0FEEB5148424093))
- **E2E proof:** full lifecycle executed on-chain — see [DEPLOYMENT.md](DEPLOYMENT.md)
- **Frontend:** Vue 3 dark UI with a preset example draw (`frontend/`)

![Live draw with validator verdicts](assets/screenshot-draw.png)

## The problem

Social giveaways run on trust: hosts quietly re-roll until a friend wins,
bot accounts flood entries, and "follow + comment to enter" rules are checked
by nobody. A traditional oracle cannot read a comment thread and decide
whether a subjective rule was met; a centralized reviewer just moves the
trust. This is exactly the gap GenLayer's Equivalence Principle fills.

## How it works

```mermaid
sequenceDiagram
    participant Host
    participant FD as FairDraw contract
    participant V as GenLayer validators (LLM)
    participant Entrant
    Host->>FD: create_draw(prize, rules, sha256(seed))
    Entrant->>FD: submit_entry(handle, evidence_url, proof)
    FD->>V: adjudicate_entry: fetch evidence page + judge 4 rules
    V-->>FD: eligible/ineligible + reason (independent re-judgement must agree)
    Host->>FD: pick_winner(seed) — checked against commitment
    FD-->>Host: winner = sha256(seed ‖ eligible ids) mod n
```

1. **`create_draw(title, prize, rules, deadline, seed_commitment)`** — host
   publishes the rules and a SHA-256 commitment to a secret seed.
2. **`submit_entry(draw_id, handle, evidence_url, proof_text)`** — one entry
   per handle per draw.
3. **`adjudicate_entry(entry_id)`** — the leader validator fetches the
   evidence page (`gl.nondet.web.get`) and an LLM judges every rule
   (`gl.nondet.exec_prompt`, JSON verdict). Other validators independently
   re-adjudicate and must agree on eligible/ineligible
   (`gl.vm.run_nondet_unsafe` + validator function). The verdict and its
   reasoning are stored on-chain. Evidence content is treated as untrusted
   data (prompt-injection hardened).
4. **`pick_winner(draw_id, seed)`** — the revealed seed is checked against
   the commitment; the winner index is derived deterministically from
   seed + sorted eligible ids. Anyone can recompute it — re-rolling is
   mathematically impossible.

Views: `get_draw`, `get_entry`, `list_draws`, `list_entries`, `stats`.
State is JSON in `TreeMap`/`DynArray`, human-readable in any explorer.

## Verified end-to-end (2026-12-14)

3 entries adjudicated by real validator LLMs: `@alice_builds` eligible,
`@bob_bots` ineligible (0/4 rules), `@carol_codes` eligible; winner
`@alice_builds` from the revealed seed. Transaction hashes and verdict
reasoning: [DEPLOYMENT.md](DEPLOYMENT.md) · raw data: `test-run.json`.

## Run locally

```bash
# frontend (Vue 3 + Vite)
cd frontend && npm install && npm run dev     # demo with preset example draw
npm run build                                  # -> frontend/dist (static)

# contract deploy + full lifecycle test (GenLayer Studio, test GEN)
~/workspace/genlayer/venv/bin/python scripts/deploy_and_test.py
```

## Repository layout

```
contracts/fairdraw.py     Intelligent Contract (Python, GenVM)
frontend/                 Vue 3 app (create / enter / adjudicate / draw)
scripts/deploy_and_test.py  deploy + e2e lifecycle via genlayer-py
assets/                   logo, cover, screenshots
DEPLOYMENT.md             addresses, tx hashes, verdicts
demo-script.md            45-second demo video storyboard
submission.md             GenLayer Portal submission draft
```

## Roadmap

- Wallet connect + live reads/writes via genlayer-js (demo mode today mirrors
  the Studio deployment)
- Prize escrow in GEN with automatic payout to the winner
- Multi-winner draws, weighted entries, appeal window with bonded re-judgement
- X/Discord evidence renderers (`gl.nondet.web.render`) for JS-heavy pages

Built by **feishi** for the GenLayer Portal.
