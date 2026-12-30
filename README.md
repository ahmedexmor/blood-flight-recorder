<div align="center">

```text
  .-------------------------------------------------.
  |  [REC *]   BLOOD FLIGHT RECORDER     310 KB     |
  |   (o)==============================(o)   v0.28  |
  |    |  NO DOUBLE CHARGE · NO LOOPS  |            |
  |    '--- bt1_ deterministic tape ---'            |
  '-------------------------------------------------'
```

# blood-flight-recorder

**When your AI agent goes rogue at 3 AM, you do not want a diary. You want a black box.**

Deterministic chaos, in-language formal proofs, and replayable `bt1_` traces for runaway AI agents — built in pure [Blood](https://github.com/anomalyco/blood) (`v0.0.28`), zero macros, zero Docker, **`310 KB`** native binary.

[![Blood v0.0.28](https://img.shields.io/badge/Blood-v0.0.28-8B2635?style=flat-square)](https://github.com/anomalyco/blood)
[![Binary 310 KB](https://img.shields.io/badge/native-310_KB-2C3539?style=flat-square)](#quickstart)
[![Proofs 3/3 Caught](https://img.shields.io/badge/mutation_gates-3%2F3_caught-3B5E42?style=flat-square)](#flight-test-verification-log)
[![License Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-5C4B3B?style=flat-square)](./LICENSE)

</div>

---

> **Pre-alpha hangar notice:** Built on **Blood `v0.0.28`** (pre-1.0, no backward-compatibility guarantee, unaudited runtime/crypto). Intended for AI agent verification, education, and research — **not for production security-critical deployments.**

## Three Ways an Agent Wrecks Your Weekend

Telling an LLM *"please be careful"* in a system prompt is not a seatbelt. `blood-flight-recorder` models the three classic disasters and lets you flip the guardrails **ON** or **OFF** in real time:

1. **Double-Charge on Tool Timeout** — A payment tool times out, the agent retries, and the customer gets billed twice. *Fix:* a compile-time `linear struct ChargePermit` that cannot be dropped or spent twice, backed by an exhaustive BFS invariant.
2. **Infinite Retry Token-Burn Loop** — Two tools politely bounce an error back and forth until your API budget evaporates. *Fix:* **Tarjan SCC temporal liveness (`<>Done`)** proving every path terminates instead of orbiting a 2-step cycle forever.
3. **Cross-Tenant Prompt-Injection Leak** — Untrusted text talks your agent into reading another tenant's shelf. *Fix:* a `caps: []` algebraic effect boundary where the policy core has no escape hatch to touch what it was never handed.

## Under the Cowling

![blood-flight-recorder architecture](./docs/architecture.svg)

Instead of gluing together TLA+, a mock framework, a chaos proxy, and a separate replay tool, Blood packs all five instruments into one **`310 KB`** native binary:

| Instrument | Blood `v0.0.28` Primitive | What It Gives You |
| --- | --- | --- |
| **Single-spend permit** | `linear struct ChargePermit` | Compile-time proof a charge cannot fire twice |
| **Safety & liveness** | `pkg/verify` (`try_explore`, `try_liveness`) | Exhaustive BFS + Tarjan SCC cycle detection (`<>Done`) |
| **Anti-BS mutation gate** | `verify.breaks` | Deliberately breaks each guard to prove the verifier notices |
| **Black-box tape** | `std.tape.replay_token` (`bt1_...`) | Deterministic replay token for every failed run |
| **Live diagrams** | `@derive(verify.Statechart)` | Mermaid statecharts derived straight from model enums |

## Quickstart

```bash
# Install Blood v0.0.28 (SHA-256 verified)
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"

# Type-check and run the embedded formal proof suite
blood check
blood test --engine vm

# Build the native release black box (310 KB)
BLOOD_CPU=native blood build --release --opt 3 --lto full -o bin/blood-flight-recorder
./bin/blood-flight-recorder --guard on
./bin/blood-flight-recorder --guard off

# Launch the local interactive cockpit on http://127.0.0.1:8790
python3 playground/server.py
```

<details>
<summary><strong>Flight-Test Verification Log</strong> (Apple M3 Pro · <code>macOS-27.3-arm64</code> · Blood <code>0.0.28 #43475fb3</code>)</summary>

Build flags: `BLOOD_CPU=native blood build --release --opt 3 --lto full` — **`310 KB` native binary**, `3/3` VM tests pass.

| Scenario | Blood Superpower | Guard **ON** Verdict | Guard **OFF** Verdict (Real Output) | Mutation Gate | Replay Token |
| --- | --- | :---: | --- | :---: | --- |
| **1. Double-Charge on Tool Timeout** | `linear ChargePermit` + BFS invariant | **`PROVED`** (`5` states, `7` edges, depth `4`) | **`VIOLATED`** (`breaks no_double_charge after 4 steps`) | **`CAUGHT`** | `bt1_13_double_charge_101_1_0_1` |
| **2. Infinite Retry Token-Burn Loop** | `pkg/verify` Tarjan SCC `liveness` (`<>Done`) | **`PROVED`** (`13` states, `17` edges, `9` SCCs) | **`VIOLATED`** (`a 2-step cycle entered 5 steps in runs forever`) | **`CAUGHT`** | `bt1_10_retry_loop_303_1_0_1` |
| **3. Cross-Tenant Prompt-Injection Leak** | `caps: []` algebraic effect boundary | **`PROVED`** (`4` states, `5` edges, depth `3`) | **`VIOLATED`** (`breaks no_cross_tenant_leak after 2 steps`) | **`CAUGHT`** | `bt1_11_tenant_leak_505_1_0_1` |

</details>

## License

Licensed under the [Apache License, Version 2.0](./LICENSE). Copyright 2026 Ahmed El Badaoui.
