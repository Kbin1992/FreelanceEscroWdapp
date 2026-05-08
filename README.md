# 🔐 GenLayer Freelance Escrow dApp

### AI-Powered Trustless Escrow — Built on GenLayer Bradbury Testnet

A fully functional escrow dApp where clients post jobs, freelancers deliver work, and AI validators automatically evaluate the deliverable — releasing or refunding payment on-chain with no human arbiter.

---

## 🔍 Architecture Analysis: How the Reputation Scorer Frontend Works

### Frontend Architecture (index.html)
Both dApps use the exact same single-file HTML/CSS/JS architecture with no build tools — pure browser-native code deployable to any static host (Vercel, Netlify, GitHub Pages).

### Wallet Connection
```
window.ethereum.request({ method: 'eth_requestAccounts' })
  → wallet_switchEthereumChain (Chain ID: 4221)
  → wallet_addEthereumChain (if not already added)
  → store connectedWallet, show app UI
```

### Contract Calls (Write)
```
MetaMask → eth_sendTransaction → {
  to:   CONTRACT_ADDRESS,
  data: toHex(JSON.stringify({ method, args })),   // GenLayer calldata
  gas:  '0x7A120'                                   // 500k gas
}
→ txHash → poll gen_getTransactionReceipt every 4s
```

### Contract Reads
```
fetch(GENLAYER_RPC, {
  body: { method: 'gen_getContractState', params: [CONTRACT_ADDRESS] }
})
→ returns full contract state as JSON object
```

### Reuse Pattern (Reputation Scorer → Escrow)
| Component | Reputation Scorer | Escrow dApp |
|-----------|------------------|-------------|
| CSS Variables | `--bg`, `--accent`, `--green`, etc. | ✅ Identical |
| Fonts | Space Mono + Syne | ✅ Identical |
| MetaMask connect | `connectWallet()` | ✅ Same logic |
| RPC helper | `rpcCall(method, params)` | ✅ Same function |
| Polling | `pollTransaction(txHash)` | ✅ Same pattern |
| Calldata encoding | `toHex(JSON.stringify(args))` | Extended with method name |
| Network | Chain ID 4221, GenLayer Bradbury | ✅ Same network |

### Files Modified
- `index.html` — Complete rewrite of UI + actions for escrow use case

---

## 📋 What It Does

```
Client deploys contract → job posted with payment locked in escrow
                        ↓
Freelancer calls accept_job() → status: IN_PROGRESS
                        ↓
Freelancer calls submit_work(proof) → status: SUBMITTED
                        ↓
evaluate() triggered → AI validators analyze proof vs criteria
                        ↓
gl.eq_principle_strict_eq() reaches consensus (YES/NO)
                        ↓
APPROVED → payment released to freelancer (COMPLETED)
REJECTED → payment refunded to client   (DISPUTED)
```

---

## 🌐 Live Resources

- **Contract:** `0x325181Da6d4877CB10F5c91Dd1289d260cc9D73A`
- **Network:** GenLayer Bradbury Testnet
- **Chain ID:** 4221
- **Explorer:** https://explorer-bradbury.genlayer.com

---

## 🔧 Contract Interface

**File:** `FreelanceEscrow.py`

| Method | Type | Description |
|--------|------|-------------|
| `__init__(job_title, job_description, acceptance_criteria)` | Constructor | Deploys contract, locks payment |
| `accept_job()` | Write | Freelancer accepts — sets status IN_PROGRESS |
| `submit_work(proof: str)` | Write | Freelancer submits proof — sets status SUBMITTED |
| `evaluate()` | Write | Triggers AI consensus evaluation |
| `get_status()` | Read | Returns current status string |
| `get_verdict()` | Read | Returns AI verdict (APPROVED/REJECTED) |
| `get_full_result()` | Read | Returns full verdict + reasoning |

**Status Flow:**
```
OPEN → IN_PROGRESS → SUBMITTED → COMPLETED (approved)
                               ↘ DISPUTED  (rejected)
```

---

## ⚙️ Setup

### Prerequisites
- MetaMask wallet
- GEN testnet tokens → [testnet-faucet.genlayer.foundation](https://testnet-faucet.genlayer.foundation)

### MetaMask Network Config
| Setting | Value |
|---------|-------|
| Network Name | GenLayer Bradbury Testnet |
| RPC URL | https://rpc.testnet-chain.genlayer.com |
| Chain ID | 4221 |
| Currency | GEN |
| Explorer | https://explorer.testnet-chain.genlayer.com |

### Run Locally
```bash
# Just open index.html in your browser
open index.html

# Or serve with any static server
npx serve .
python3 -m http.server 3000
```

### Deploy to Vercel
```bash
npx vercel --prod
# or push to GitHub and connect via Vercel dashboard
```

---

## 🤖 How the AI Evaluation Works

The `evaluate()` method uses GenLayer's Equivalence Principle:

```python
def ai_call():
    return gl.exec_prompt(prompt)

result = gl.eq_principle_strict_eq(ai_call)
```

- **5 independent AI validators** each run the prompt
- The **Equivalence Principle** ensures all validators agree on the same YES/NO verdict
- If consensus is reached → verdict stored on-chain, payment distributed
- This is **non-deterministic** — expect 45–90 seconds for consensus

---

## 🏗️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Blockchain | GenLayer Bradbury Testnet |
| Smart Contract | Python Intelligent Contract |
| AI Consensus | `gl.eq_principle_strict_eq` |
| Frontend | Vanilla HTML / CSS / JavaScript |
| Wallet | MetaMask (window.ethereum) |
| Fonts | Space Mono + Syne (Google Fonts) |
| Hosting | Vercel |

---

## 📦 Project Structure

```
genlayer-freelance-escrow-dapp/
├── index.html          ← Complete dApp frontend (single file)
├── FreelanceEscrow.py  ← GenLayer Intelligent Contract
├── vercel.json         ← Vercel deployment config
└── README.md           ← This file
```

---

## 🏆 Hackathon

Submitted to the **GenLayer Bradbury Builders Hackathon**
- Portal: [portal.genlayer.foundation](https://portal.genlayer.foundation)

---

## 📄 License

MIT
