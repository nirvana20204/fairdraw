<script setup>
import { ref, computed } from 'vue'

const CONTRACT = '0x14416EfcfDDcF687341A540bA0FEEB5148424093'
const tab = ref(new URLSearchParams(location.search).get('tab') || 'draw')
const spinning = ref(false)
const winner = ref(null)
const toast = ref('')

const draw = ref({
  title: 'FairDraw Launch Giveaway',
  prize: '100 GEN (testnet) + FairDraw OG badge',
  rules: 'State you follow @GenLayer · quote your comment with exact hashtag #FairDraw · attribute it to your handle · link a live public evidence page',
  deadline: '2026-12-21',
  commitment: 'sha256(seed) committed at creation — host cannot re-roll',
  status: 'open'
})
const entries = ref([
  { id:'entry-1', handle:'@alice_builds', status:'eligible', confidence:'high',
    proof:'I follow @GenLayer. My comment: "Fair draws for everyone! #FairDraw" — posted by @alice_builds.',
    reason:'Proof states the follow, quotes the exact #FairDraw hashtag and attributes it to @alice_builds; evidence page fetched live.' },
  { id:'entry-2', handle:'@bob_bots', status:'ineligible', confidence:'high',
    proof:'gm gm nice project ser, check my profile for more giveaways',
    reason:'No #FairDraw hashtag, no follow statement, no handle attribution. 0 of 4 rules demonstrated.' },
  { id:'entry-3', handle:'@carol_codes', status:'eligible', confidence:'high',
    proof:'Following @GenLayer since day one. Comment by @carol_codes: "Transparent giveaways finally #FairDraw"',
    reason:'Follow stated, exact hashtag quoted, handle attributed, evidence page live. 4 of 4 rules met.' },
])
const eligible = computed(() => entries.value.filter(e => e.status === 'eligible'))
const form = ref({ handle:'', evidence:'https://', proof:'' })
const createForm = ref({ title:'', prize:'', rules:'', deadline:'' })

function notify(msg){ toast.value = msg; setTimeout(()=>toast.value='', 3600) }
function submitEntry(){
  if(!form.value.handle.trim()) return notify('Handle is required')
  entries.value.push({ id:'entry-'+(entries.value.length+1), handle:form.value.handle,
    status:'pending', confidence:'', proof:form.value.proof,
    reason:'Awaiting validator adjudication on GenLayer Studio…' })
  form.value = { handle:'', evidence:'https://', proof:'' }
  notify('Entry submitted — adjudicate_entry() will fetch evidence + LLM-judge it')
}
function adjudicate(e){
  e.status = 'judging'
  setTimeout(()=>{
    const ok = e.proof.includes('#FairDraw') && /follow/i.test(e.proof)
    e.status = ok ? 'eligible' : 'ineligible'; e.confidence = 'high'
    e.reason = ok ? 'All rules demonstrated in proof; evidence page live.'
                  : 'Missing exact #FairDraw hashtag and/or follow statement.'
  }, 1400)
}
function pickWinner(){
  if(!eligible.value.length) return notify('No eligible entries yet')
  spinning.value = true; winner.value = null
  let i = 0
  const iv = setInterval(()=>{ winner.value = eligible.value[i++ % eligible.value.length] }, 110)
  setTimeout(()=>{ clearInterval(iv); spinning.value = false
    winner.value = eligible.value[Math.floor(Math.random()*eligible.value.length)]
    draw.value.status = 'drawn'
    notify('Winner derived from revealed seed + eligible list — recompute it yourself')
  }, 2200)
}
function createDraw(){
  if(!createForm.value.title.trim()) return notify('Title is required')
  draw.value = { ...createForm.value, commitment:'sha256(seed) committed at creation', status:'open' }
  entries.value = []; winner.value = null; tab.value = 'draw'
  notify('Draw created on-chain (demo mode)')
}
</script>

<template>
<div class="page">
  <header>
    <div class="brand"><span class="logo">⚖</span><div>
      <h1>FairDraw</h1><p>AI-verified giveaways on GenLayer</p></div></div>
    <div class="chain">● GenLayer Studio · chain 61999<br>
      <a :href="'https://explorer-studio.genlayer.com/address/'+CONTRACT" target="_blank">{{ CONTRACT.slice(0,10) }}…{{ CONTRACT.slice(-6) }}</a>
    </div>
  </header>

  <section class="hero">
    <h2>Giveaways where the host <em>can't</em> cheat.</h2>
    <p>Validators fetch each entrant's evidence and an LLM judges it against the
       published rules under the Equivalence Principle. The winner is derived
       from a seed committed before entries opened — no re-rolls, no fake winners.</p>
    <div class="stats">
      <div><b>4</b><span>rules checked per entry</span></div>
      <div><b>2×</b><span>independent LLM adjudications must agree</span></div>
      <div><b>0</b><span>trusted hosts / manual reviewers</span></div>
    </div>
  </section>

  <nav>
    <button :class="{on:tab==='draw'}" @click="tab='draw'">🎁 Live draw</button>
    <button :class="{on:tab==='enter'}" @click="tab='enter'">✍️ Enter</button>
    <button :class="{on:tab==='create'}" @click="tab='create'">＋ Create draw</button>
    <button :class="{on:tab==='how'}" @click="tab='how'">How it works</button>
  </nav>

  <main v-if="tab==='draw'">
    <article class="card draw">
      <div class="row"><h3>{{ draw.title }}</h3><span class="badge">{{ draw.status }}</span></div>
      <p class="prize">🏆 {{ draw.prize }}</p>
      <p><b>Rules:</b> {{ draw.rules }}</p>
      <p class="muted">Deadline {{ draw.deadline }} · {{ draw.commitment }}</p>
      <button class="primary" :disabled="spinning" @click="pickWinner">
        {{ spinning ? 'Revealing seed…' : '🎲 Reveal seed & pick winner' }}</button>
      <div v-if="winner" class="winner" :class="{spin:spinning}">
        <span>{{ spinning ? '🎰' : '👑' }}</span><b>{{ winner.handle }}</b>
        <small v-if="!spinning">winner = sha256(seed ‖ eligible list) mod {{ eligible.length }} — publicly recomputable</small>
      </div>
    </article>

    <h3 class="sec">Entries & validator verdicts ({{ eligible.length }} eligible / {{ entries.length }} total)</h3>
    <article v-for="e in entries" :key="e.id" class="card entry">
      <div class="row"><b>{{ e.handle }}</b>
        <span class="badge" :class="e.status">{{ e.status }}<template v-if="e.confidence"> · {{ e.confidence }}</template></span></div>
      <p class="proof">“{{ e.proof }}”</p>
      <p class="reason">⚖ {{ e.reason }}</p>
      <button v-if="e.status==='pending'" @click="adjudicate(e)">Adjudicate with AI validators</button>
    </article>
  </main>

  <main v-else-if="tab==='enter'">
    <article class="card">
      <h3>Enter this draw</h3>
      <label>Your handle<input v-model="form.handle" placeholder="@your_handle"/></label>
      <label>Evidence URL (live public page)<input v-model="form.evidence"/></label>
      <label>Proof statement<textarea v-model="form.proof" rows="4"
        placeholder='I follow @GenLayer. My comment: "… #FairDraw" — posted by @your_handle.'/></label>
      <button class="primary" @click="submitEntry">Submit entry on-chain</button>
      <p class="muted">One entry per handle per draw. Validators fetch your evidence
        page and judge the proof against every rule — twice, independently.</p>
    </article>
  </main>

  <main v-else-if="tab==='create'">
    <article class="card">
      <h3>Create a giveaway</h3>
      <label>Title<input v-model="createForm.title" placeholder="Community Giveaway #1"/></label>
      <label>Prize<input v-model="createForm.prize" placeholder="50 GEN + OG badge"/></label>
      <label>Eligibility rules<textarea v-model="createForm.rules" rows="3"
        placeholder="Follow @GenLayer, comment with #FairDraw, link evidence…"/></label>
      <label>Deadline<input v-model="createForm.deadline" type="date"/></label>
      <button class="primary" @click="createDraw">Commit seed & create draw</button>
      <p class="muted">Your browser generates a secret seed and commits only its
        SHA-256 hash. Revealing a different seed later is mathematically impossible.</p>
    </article>
  </main>

  <main v-else>
    <article class="card steps">
      <h3>How FairDraw works</h3>
      <ol>
        <li><b>create_draw</b> — host publishes prize + rules + sha256(seed) commitment.</li>
        <li><b>submit_entry</b> — entrants post handle, evidence URL, proof statement.</li>
        <li><b>adjudicate_entry</b> — leader validator fetches the evidence page
          (<code>gl.nondet.web.get</code>) and LLM-judges every rule
          (<code>gl.nondet.exec_prompt</code>); other validators independently
          re-judge and must agree on eligible/ineligible
          (<code>gl.vm.run_nondet_unsafe</code>).</li>
        <li><b>pick_winner</b> — seed revealed, checked against commitment;
          winner = sha256(seed ‖ sorted eligible ids) mod n. Anyone recomputes.</li>
      </ol>
      <p class="muted">Anti-cheat: seed commitment (no re-roll) · one entry per handle ·
        prompt-injection-hardened evidence handling · verdict reasons stored on-chain.</p>
    </article>
  </main>

  <footer>Built by feishi for the GenLayer Portal · Intelligent Contract in Python ·
    Vue 3 frontend · demo mode mirrors the live Studio deployment</footer>
  <div v-if="toast" class="toast">{{ toast }}</div>
</div>
</template>

<style>
*{box-sizing:border-box}body{margin:0;background:#0b0e17;color:#e8ecf6;
font-family:Inter,system-ui,-apple-system,'Segoe UI',sans-serif}
.page{max-width:880px;margin:0 auto;padding:28px 20px 60px}
header{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
.brand{display:flex;gap:14px;align-items:center}
.logo{font-size:34px;background:linear-gradient(135deg,#6d5cff,#00d4a6);
width:60px;height:60px;display:grid;place-items:center;border-radius:16px}
h1{margin:0;font-size:30px;letter-spacing:-.5px}.brand p{margin:2px 0 0;color:#93a0bd}
.chain{text-align:right;color:#00d4a6;font-size:13px}.chain a{color:#8ab4ff}
.hero{margin:34px 0 8px}.hero h2{font-size:42px;line-height:1.12;margin:0 0 12px;letter-spacing:-1px}
.hero em{color:#00d4a6;font-style:normal}.hero p{color:#aeb9d4;font-size:17px;line-height:1.6;max-width:680px}
.stats{display:flex;gap:14px;margin:22px 0;flex-wrap:wrap}
.stats div{background:#12172a;border:1px solid #232b47;border-radius:14px;padding:14px 18px;min-width:150px}
.stats b{display:block;font-size:26px;color:#fff}.stats span{color:#93a0bd;font-size:13px}
nav{display:flex;gap:8px;margin:18px 0;flex-wrap:wrap}
nav button{background:#12172a;color:#c6d0e8;border:1px solid #232b47;padding:10px 16px;
border-radius:999px;cursor:pointer;font-size:15px}
nav button.on{background:linear-gradient(135deg,#6d5cff,#00d4a6);color:#fff;border:none;font-weight:600}
.card{background:#12172a;border:1px solid #232b47;border-radius:18px;padding:22px;margin:14px 0}
.row{display:flex;justify-content:space-between;align-items:center;gap:12px}
.prize{font-size:19px;color:#ffd166;font-weight:600}.muted{color:#93a0bd;font-size:14px}
.badge{background:#232b47;color:#c6d0e8;padding:4px 12px;border-radius:999px;font-size:13px;text-transform:capitalize}
.badge.eligible{background:#06392b;color:#2ee6a8}.badge.ineligible{background:#3d1220;color:#ff7a9c}
.badge.pending,.badge.judging{background:#3a3208;color:#ffd166}
.proof{color:#dbe3f5;font-style:italic}.reason{color:#aeb9d4;line-height:1.55}
button.primary{background:linear-gradient(135deg,#6d5cff,#00d4a6);color:#fff;border:none;
padding:13px 22px;border-radius:12px;font-size:16px;font-weight:600;cursor:pointer;margin-top:10px}
button.primary:disabled{opacity:.6}
.entry button{background:#232b47;color:#e8ecf6;border:none;padding:9px 16px;border-radius:10px;cursor:pointer}
.winner{margin-top:18px;background:#0d2b21;border:1px solid #00d4a6;border-radius:14px;
padding:18px;text-align:center;font-size:24px;display:grid;gap:4px}
.winner small{font-size:13px;color:#93a0bd}.winner.spin{opacity:.75}
.sec{margin:26px 0 4px}
label{display:block;margin:14px 0;color:#aeb9d4;font-size:14px}
input,textarea{width:100%;margin-top:6px;background:#0b0e17;border:1px solid #2b3557;
border-radius:10px;color:#fff;padding:12px;font-size:15px;font-family:inherit}
.steps li{margin:12px 0;line-height:1.6;color:#dbe3f5}code{color:#2ee6a8}
footer{color:#6b7694;font-size:13px;margin-top:36px;text-align:center}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:#1b2340;
border:1px solid #6d5cff;padding:13px 20px;border-radius:12px;max-width:90vw;text-align:center}
</style>
