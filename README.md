# blood-flight-recorder

**Deterministic chaos, formal proofs, and replayable black-box traces for AI agents — written in pure [Blood](https://github.com/anomalyco/blood) (`v0.0.28`).**

> **Pre-alpha notice:** Built on **Blood `v0.0.28`** (pre-1.0, no backward-compatibility guarantee, unaudited runtime/crypto). Intended for AI agent verification, education, and research — **not for production security-critical deployments.**

![blood-flight-recorder architecture](./docs/architecture.svg)

## Why This Exists (Blood's Real Unfair Moat)

Instead of competing on raw integer loops with C++20/Rust, `blood-flight-recorder` showcases what **only Blood collapses into a single tiny zero-macro package (`310 KB`)**:

1. **Compile-time linear permits (`linear struct ChargePermit`):** Cannot be dropped or reused twice — prevents double-charges before code even runs.
2. **In-language formal model checking (`pkg/verify`):** Exhaustive BFS state-space exploration (`try_explore`) + **Tarjan SCC temporal liveness (`try_liveness` `<>Done`)**.
3. **Fail-first mutation gate (`verify.breaks`):** Proves the verifier actually catches every injected bug (`CAUGHT`), eliminating vacuous proofs.
4. **Deterministic `bt1_` replay tokens (`std.tape.replay_token`):** Compact reproducible seeds for failed runs.
5. **Auto-generated Mermaid statecharts (`@derive(verify.Statechart)`):** Docs stay synced with actual model enums.

## 3 Relatable AI Agent Failure Modes (Verified Live Outputs)

Measured on Apple M3 Pro (`macOS-27.3-arm64`), Blood `0.0.28 (#43475fb3)`, `BLOOD_CPU=native blood build --release --opt 3 --lto full` (**`310 KB` native binary**, `3/3` VM tests pass):

| Scenario | Blood Superpower | Guard **ON** Verdict | Guard **OFF** Verdict (Real Output) | Mutation Gate | Replay Token |
| --- | --- | :---: | --- | :---: | --- |
| **1. Double-Charge on Tool Timeout** | `linear ChargePermit` + BFS invariant | **`PROVED`** (`5` states, `7` edges, depth `4`) | **`VIOLATED`** (`breaks no_double_charge after 4 steps`) | **`CAUGHT`** | `bt1_13_double_charge_101_1_0_1` |
| **2. Infinite Retry Token-Burn Loop** | `pkg/verify` Tarjan SCC `liveness` (`<>Done`) | **`PROVED`** (`13` states, `17` edges, `9` SCCs) | **`VIOLATED`** (`a 2-step cycle entered 5 steps in runs forever`) | **`CAUGHT`** | `bt1_10_retry_loop_303_1_0_1` |
| **3. Cross-Tenant Prompt-Injection Leak** | `caps: []` algebraic effect boundary | **`PROVED`** (`4` states, `5` edges, depth `3`) | **`VIOLATED`** (`breaks no_cross_tenant_leak after 2 steps`) | **`CAUGHT`** | `bt1_11_tenant_leak_505_1_0_1` |

## Quickstart & Local Interactive Playground

```bash
# Install Blood v0.0.28 (SHA-256 verified)
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"

# Verify types + run embedded formal proof tests
blood check
blood test --engine vm

# Build native release binary (310 KB)
BLOOD_CPU=native blood build --release --opt 3 --lto full -o bin/blood-flight-recorder
./bin/blood-flight-recorder --guard on
./bin/blood-flight-recorder --guard off

# Launch live interactive playground on http://127.0.0.1:8790
python3 playground/server.py
```

## License

Licensed under the [Apache License, Version 2.0](./LICENSE). Copyright 2026 Ahmed El Badaoui.
