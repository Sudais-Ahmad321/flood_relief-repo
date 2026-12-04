# ReliefOps — Flood Relief Multi-Constraint Operations Agent

**HackSphere 2026 | GDG On Campus COMSATS University Attock**

ReliefOps is a hybrid **LLM-Reading + Deterministic-Solving** agent system that ingests messy flood-relief message packs (English & Roman Urdu), resolves conflicts and stale data, plans a valid 5-day relief operation across all 6 operational areas, handles live message updates within strict call/time budgets, and catches plausible-but-wrong messages with exact rule citations.

---

## Architecture: Why Hybrid?

> *"Use a model where language needs reading, and plain code where arithmetic will do."*

1. **Generic Message Parser (`src/parser.py`)** — Splits any `.txt` message pack or single live update into messages with zero hardcoded domain facts.
2. **Bilingual Semantic Extractor (`src/extractor.py`)** — Uses **1 compact LLM call** (`area="reading"`) to translate English & Roman Urdu messages into typed structured facts, rules, proposed claims, and unseen custom constraints. Zero arithmetic is performed by the LLM.
3. **Deterministic Rule & Conflict Validator (`src/validator.py`)** — Checks every fact and proposed claim against hard constraints in plain Python (0 tokens):
   - Supersedes stale quotes (`STALE_RATE_SUPERSEDED`)
   - Flags non-operational noise (`OPERATIONAL_RELEVANCE`)
   - Resolves conflicting counts using the pack's stated policy (`FAMILY_COUNT_POLICY_HIGHER`)
   - Rejects invalid live claims with exact rule & math (`TRANSPORT_WEIGHT_LIMIT`, `RESTRICTED_FUND_NO_TRANSFER`, `ROAD_CLOSURE_RESTRICTION`, `MEDICAL_COLD_CHAIN_RULE`, `VOLUNTEER_MAX_HOURS`, `DOCTOR_HOURS_LIMIT`).
4. **Deterministic 6-Area Operations Solver (`src/solver.py`)** — Computes Shelter, Food, Transport, Medical, Budget (strictly segregated pools + tranche cash-flow + shortfall priority hierarchy), and Volunteer Shifts (including doctor hours) with full message provenance.
5. **Targeted Unseen-Constraint Router (`src/engine.py`)** — If a live message introduces an unseen qualitative rule (e.g., unloading curfew), makes **1 targeted LLM call** tagged strictly with that affected area. Otherwise, deterministic Python updates all affected numbers in **0 extra tokens**.
6. **Exact Token Tracer & Exporter (`src/tracer.py`, `src/exporter.py`)** — Logs every numbered model call with exact API-reported token counts (never estimated) and saves `output/final_plan_and_trace.txt` ready for submission.

---

## Quick Start (2 Minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Your Model (Supports +10 Bonus Local Small Models!)
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

- **Option A — Local Laptop via Ollama (+10 Bonus Points, Offline, Free):**
  ```bash
  ollama pull qwen2.5:7b-instruct
  ```
  Set `LLM_PROVIDER=ollama` and `OLLAMA_MODEL=qwen2.5:7b-instruct` in `.env`.
- **Option B — Gemini API (Fast, Ultra-Low Cost, Great Roman Urdu):**
  Set `LLM_PROVIDER=gemini`, `GEMINI_API_KEY=...`, `GEMINI_MODEL=gemini-2.5-flash-lite`.
- **Option C — OpenAI-Compatible (Groq / OpenAI):**
  Set `LLM_PROVIDER=openai`, `OPENAI_BASE_URL=https://api.groq.com/openai/v1`, `OPENAI_API_KEY=...`, `OPENAI_MODEL=llama-3.1-8b-instant`.

### 3. Run with ONE Command (Same Command for Pack & Every Live Update!)
```bash
# Initial full message pack
python relief_agent.py samples/sample_pack.txt

# Live update 1 (automatically detects active session & updates plan)
python relief_agent.py samples/update_1_rate_change.txt

# Live update 2 (plausible-but-wrong message — caught & rejected!)
python relief_agent.py samples/update_2_wrong_truck.txt
```
Output file ready for form upload: **`output/final_plan_and_trace.txt`**

### 4. Launch the Mission Control Web UI
```bash
uvicorn web_app:app --reload --port 8000
```
Open **http://localhost:8000** — upload packs/updates, inspect all 6 areas, review flagged/rejected messages, inspect the numbered trace & exact tokens, and download `final_plan_and_trace.txt`.

### 5. Run Offline Verification Suite
```bash
python tests/test_engine.py
```

---

## Judge Q&A Cheat Sheet (For All 3 Team Members)

- **Why only 1 call on the initial pack and 1–2 calls on updates?**
  Because LLMs excel at reading messy bilingual prose (English + Roman Urdu) into JSON, while Python guarantees 100% exact arithmetic and rule validation at 0 token cost. This puts us in the top token-efficiency tier while preventing hallucinated math.
- **How do you know which areas will make model calls before running a live message?**
  `reading` always makes 1 call to parse the new message. No other area makes a model call unless the message introduces an **unseen qualitative constraint** — in which case only that single affected area makes 1 targeted call.
- **What happens if the LLM returns broken JSON or times out?**
  `_call_json_with_retry` cleans markdown fences/trailing commas and retries once. If it still fails, `engine.py` catches the exception, logs `SAFE_FALLBACK` in the trace, and preserves the last valid plan untouched.
- **What breaks if you remove `validator.py`?**
  Stale quotes (like old Rs 220/kg) could overwrite new rates, conflicting family counts wouldn't follow the stated "higher count" policy, and plausible-but-wrong live messages (like 10,080 kg in a 1,000 kg truck) would corrupt the valid plan.
- **What is your shortfall priority rule?**
  (1) Life-safety cold-chain medical, (2) Women & children separate shelter (70%), (3) Daily food rations, (4) Bedding kits, (5) Consolidated secondary transport — while strictly forbidding cross-pool fund transfers.
