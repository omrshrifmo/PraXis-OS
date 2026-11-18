# System Patterns: PraXis OS

## Architecture & Subsystems
PraXis OS is decomposed into 8 decoupled packages under `src/`:
1. `praxis_os`: Core kernel, 76 stdio JSON-RPC MCP tools, SQLite WAL spine (`praxis_os.db`), CLI.
2. `praxis_mind`: Reasoning & memory: Bifrost 4-Tier router, 10 free API tiers, 12 WebChat bridges, Tier 0 ML Oracle, FTS5+vector vault.
3. `praxis_forge`: Construction engine: 22 subagent genomes, parallel worktree manager, APE/Zig/WASM/Tauri builders, ProductSynthesizer.
4. `praxis_sentinel`: Quality & security: 12-Gate Proof-of-Done, Z3 SMT formal verifier, BrandLinter, chaos simulator.
5. `praxis_aegis`: 24/7 autonomous daemon, 5 lifecycle hooks (`SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`), 64MB cgroups scope.
6. `praxis_genesis`: BMAD product discovery, SpecKit, billing/monetization adapters (Stripe, LemonSqueezy, Paymob, Fawry).
7. `praxis_command`: Human control plane: HTTP server (`127.0.0.1:8420`), SSE AG-UI stream, 9 WCAG 2.1 AA HTML apps, Android WebView APK.
8. `praxis_silicon`: Hardware profiler, RISC-V simulator, resource ceiling optimizer.

## Key Invariants
- Decoupling score $\ge 94/100$, 0 cyclic imports across modules.
- Dual-database WAL synchronization (`~/.gemini/config/memory/praxis_os.db` and `/cache/praxis/praxis_os.db`).
- All interactive single-file apps bounded strictly between $20\text{ KB}$ and $100\text{ KB}$.
- Zero reliance on external CDNs or always-on heavy LLM daemons.
