# PraXis OS Master Engineering & Operations Handbook
> **Version:** 5.4.0  
> **Tagline:** Intelligence, made real.  
> **Core Promise:** From intent to living software.  
> **Classification:** Sovereign Production Autonomous Software Civilization  
> **Runtime Environment:** CachyOS Linux (Kernel 7.3+), Hyprland Wayland, Android Termux / PWA  
> **Target Substrate:** Single-binary APE, Python 3.12+, SQLite WAL Dual-Sync, Z3 SMT Theorem Prover  

---

## Section 1: Brand Constitution & 8-Module System Taxonomy

PraXis OS is living software. It executes missions from natural language intent directly to verified,
deployable, production-ready software without human manual intervention. Every operation adheres
to deterministic sovereignty, strict RAM ceilings (<= 64MB per worker), and mathematical formal verification.

### 1.1 The 8 Core Subsystems

| Sub-Brand Module | Binary / Service | Port / Protocol | Architectural Substrate & Core Role |
| :--- | :--- | :--- | :--- |
| **PraXis** | Master Brand | N/A | The Autonomous Software Civilization ("From intent to living software.") |
| **PraXis OS** | `praxis-os` (`autonomy-kernel`) | stdio JSON-RPC 2.0 | 20-table SQLite WAL spine (`~/.cache/praxis/praxis_os.db`), 76 native MCP tools, cross-OS APE runtime |
| **PraXis Mind** | `praxis-mind` | Internal IPC / CDP | Reasoning & planning: Bifrost 4-Tier router, 12 WebChat council, ML Oracle, <1ms FTS5 vault |
| **PraXis Forge** | `praxis-forge` | Fork/Exec & Worktree | Engineering & construction: 22 subagent genomes, 11 peer engines, Zig/APE/WASM/Tauri builders |
| **PraXis Sentinel** | `praxis-sentinel` | Z3 SMT / cgroups | Assurance & security: 12-Gate Proof-of-Done, Z3 SMT prover, chaos load simulation, legal bots |
| **PraXis Aegis** | `praxis-aegis` (`praxis-aegis.service`) | systemd daemon | 24/7 autonomous daemon, 5 lifecycle hooks, RTK token compression, 64MB cgroups |
| **PraXis Genesis** | `praxis-genesis` | REST / YAML | BMAD product discovery, market validator, Stripe/Paymob/Fawry monetization, SEO/AEO engine |
| **PraXis Command** | `praxis-command` (`praxis-command.service`) | HTTP `:8420`, HTTPS `:8443` | Linux Desktop, Android PWA/APK, ntfy push cards, whisper.cpp voice bridge, 9 HTML apps |
| **PraXis Silicon** | `praxis-silicon` | Profiler & Perf | Hardware-software co-design profiler, RISC-V simulator, CPU/RAM/energy substrate optimizer |

### 1.2 Brand Voice & Copywriting Constraints
- **Banned English Hype Words:** `magic`, `replace humans`, `fully hands-off`, `guaranteed`, `unlimited`, `unstoppable`, `sentient`, `godlike`.
- **Authentic Egyptian Arabic (`ar-EG`) Rule:** Always use `شغلك`, `مشروعك`, or `شركتك`. Strictly block `بيزنسك` across all UI and documentation.
- **Color Palette:** Void Black (`#090A0F`), Graphite (`#121521`), Electric Cyan (`#00F0FF`), Quantum Green (`#10B981`), Plasma Violet (`#8B5CF6`), Solar Amber (`#F59E0B`), Crimson (`#EF4444`).

---

## Section 2: Complete Reference Table & JSON Schemas for All 76 Native MCP Tools

PraXis OS exposes 76 native MCP tools over standard JSON-RPC 2.0 (`praxis-os --mcp-stdio`) with 0 MB idle background RAM.

### Tool #01: `kernel_a2a_federation`
**Description:** Google A2A agent federation: discover, invoke, and compose remote agents  
**Parameter Schema:**
- `agent_url` (`string`) *(required)*: 
- `task` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "kernel_a2a_federation",
    "arguments": {
      "agent_url": "sample_value",
      "task": "sample_value"
    }
  }
}
```

### Tool #02: `kernel_acp_ide_bridge`
**Description:** Cross-IDE Agent Communication Protocol and multi-editor sync bridge  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `ide` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "kernel_acp_ide_bridge",
    "arguments": {
      "ide": "sample_value",
      "action": "sample_value"
    }
  }
}
```

### Tool #03: `kernel_allocate_fleet`
**Description:** Dynamically allocate subagent fleet with non-overlapping file locks  
**Parameter Schema:**
- `genomes` (`array`) *(optional)*: 
- `task` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "kernel_allocate_fleet",
    "arguments": {
      "task": "sample_value",
      "genomes": 1
    }
  }
}
```

### Tool #04: `kernel_app_bridge`
**Description:** On-demand CLI/MCP dispatcher across 24 PC applications  
**Parameter Schema:**
- `app` (`string`) *(required)*: 
- `args` (`array`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "tools/call",
  "params": {
    "name": "kernel_app_bridge",
    "arguments": {
      "app": "sample_value",
      "args": 1
    }
  }
}
```

### Tool #05: `kernel_arch_health`
**Description:** 5-dimension coupling, cycle, and complexity architecture score  
**Parameter Schema:**
- `path` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "method": "tools/call",
  "params": {
    "name": "kernel_arch_health",
    "arguments": {
      "path": "sample_value"
    }
  }
}
```

### Tool #06: `kernel_backup_restore`
**Description:** Trigger deterministic ecosystem SHA-256 backup or restore dry-run validation  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `destination` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 6,
  "method": "tools/call",
  "params": {
    "name": "kernel_backup_restore",
    "arguments": {
      "action": "sample_value",
      "destination": "sample_value"
    }
  }
}
```

### Tool #07: `kernel_benchmark`
**Description:** Sub-64MB RAM performance profiler and lowspec-verify runner  
**Parameter Schema:**
- `cmd` (`string`) *(required)*: 
- `runs` (`integer`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 7,
  "method": "tools/call",
  "params": {
    "name": "kernel_benchmark",
    "arguments": {
      "cmd": "sample_value",
      "runs": 1
    }
  }
}
```

### Tool #08: `kernel_blackboard`
**Description:** Read from or write to shared multi-agent blackboard in SQLite WAL  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `key` (`string`) *(optional)*: 
- `value` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 8,
  "method": "tools/call",
  "params": {
    "name": "kernel_blackboard",
    "arguments": {
      "action": "sample_value",
      "key": "sample_value",
      "value": "sample_value"
    }
  }
}
```

### Tool #09: `kernel_blast_radius`
**Description:** Compute 1-hop and 2-hop causal graph blast radius and risk score  
**Parameter Schema:**
- `hops` (`integer`) *(optional)*: 
- `target` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 9,
  "method": "tools/call",
  "params": {
    "name": "kernel_blast_radius",
    "arguments": {
      "target": "sample_value",
      "hops": 1
    }
  }
}
```

### Tool #10: `kernel_browser_proof`
**Description:** WCAG 2.1 AA, <=100KB payload, RTL/LTR layout verification  
**Parameter Schema:**
- `url` (`string`) *(required)*: 
- `viewports` (`array`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 10,
  "method": "tools/call",
  "params": {
    "name": "kernel_browser_proof",
    "arguments": {
      "url": "sample_value",
      "viewports": 1
    }
  }
}
```

### Tool #11: `kernel_budget_status`
**Description:** Report live token savings, compression ratio, cache hits, burn rate  
**Parameter Schema:**
- *None (parameterless tool invocation)*
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 11,
  "method": "tools/call",
  "params": {
    "name": "kernel_budget_status",
    "arguments": {}
  }
}
```

### Tool #12: `kernel_chaos_monkey`
**Description:** Inject random failures into running services to test resilience  
**Parameter Schema:**
- `duration_seconds` (`integer`) *(optional)*: 
- `failure_type` (`string`) *(optional)*: 
- `target` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 12,
  "method": "tools/call",
  "params": {
    "name": "kernel_chaos_monkey",
    "arguments": {
      "target": "sample_value",
      "failure_type": "sample_value",
      "duration_seconds": 1
    }
  }
}
```

### Tool #13: `kernel_checkpoint`
**Description:** Create atomic git ref and directory snapshot checkpoint  
**Parameter Schema:**
- `message` (`string`) *(required)*: 
- `tag` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 13,
  "method": "tools/call",
  "params": {
    "name": "kernel_checkpoint",
    "arguments": {
      "message": "sample_value",
      "tag": "sample_value"
    }
  }
}
```

### Tool #14: `kernel_chrome_extension_bridge`
**Description:** CDP :9222 live Chrome/Chromium remote debugging bridge  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `selector` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 14,
  "method": "tools/call",
  "params": {
    "name": "kernel_chrome_extension_bridge",
    "arguments": {
      "action": "sample_value",
      "selector": "sample_value"
    }
  }
}
```

### Tool #15: `kernel_colab_offload`
**Description:** Dispatch heavy GPU/TPU jobs to Google Colab and tear down VMs on completion  
**Parameter Schema:**
- `notebook` (`string`) *(required)*: 
- `runtime` (`string`) *(optional)*: 
- `timeout_minutes` (`integer`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 15,
  "method": "tools/call",
  "params": {
    "name": "kernel_colab_offload",
    "arguments": {
      "notebook": "sample_value",
      "runtime": "sample_value",
      "timeout_minutes": 1
    }
  }
}
```

### Tool #16: `kernel_compile_mission`
**Description:** Compile a natural language goal into a Level-4 Autonomy MISSION.yaml spec  
**Parameter Schema:**
- `mission` (`string`) *(required)*: Mission description in natural language
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 16,
  "method": "tools/call",
  "params": {
    "name": "kernel_compile_mission",
    "arguments": {
      "mission": "sample_value"
    }
  }
}
```

### Tool #17: `kernel_computer_use`
**Description:** Wayland/Hyprland window state, browser a11y DOM tree inspection, or Context7 retrieval  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `target` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 17,
  "method": "tools/call",
  "params": {
    "name": "kernel_computer_use",
    "arguments": {
      "action": "sample_value",
      "target": "sample_value"
    }
  }
}
```

### Tool #18: `kernel_context_graph`
**Description:** Unified Context7 live docs, Exa patterns, and SQLite causal world model  
**Parameter Schema:**
- `topic` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 18,
  "method": "tools/call",
  "params": {
    "name": "kernel_context_graph",
    "arguments": {
      "topic": "sample_value"
    }
  }
}
```

### Tool #19: `kernel_cowork`
**Description:** Duet pair-programming session state, live canvas synchronization  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `session_id` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 19,
  "method": "tools/call",
  "params": {
    "name": "kernel_cowork",
    "arguments": {
      "action": "sample_value",
      "session_id": "sample_value"
    }
  }
}
```

### Tool #20: `kernel_cross_build`
**Description:** Multi-OS APE & Zig CC compiler with <=64MB RAM ceiling  
**Parameter Schema:**
- `src` (`string`) *(required)*: 
- `target` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 20,
  "method": "tools/call",
  "params": {
    "name": "kernel_cross_build",
    "arguments": {
      "src": "sample_value",
      "target": "sample_value"
    }
  }
}
```

### Tool #21: `kernel_data_connector`
**Description:** Zero-daemon DuckDB & SQLite WAL analytical query engine  
**Parameter Schema:**
- `db` (`string`) *(optional)*: 
- `query` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 21,
  "method": "tools/call",
  "params": {
    "name": "kernel_data_connector",
    "arguments": {
      "query": "sample_value",
      "db": "sample_value"
    }
  }
}
```

### Tool #22: `kernel_db_heal`
**Description:** Universal cross-OS SQLite schema healer  
**Parameter Schema:**
- `db_path` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 22,
  "method": "tools/call",
  "params": {
    "name": "kernel_db_heal",
    "arguments": {
      "db_path": "sample_value"
    }
  }
}
```

### Tool #23: `kernel_doctor`
**Description:** Self-healing health check and diagnostics (<50ms budget)  
**Parameter Schema:**
- `fix` (`boolean`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 23,
  "method": "tools/call",
  "params": {
    "name": "kernel_doctor",
    "arguments": {
      "fix": 1
    }
  }
}
```

### Tool #24: `kernel_ebpf_trace`
**Description:** eBPF kernel probe for syscall tracing, perf analysis, and memory leak detection  
**Parameter Schema:**
- `duration_seconds` (`integer`) *(optional)*: 
- `event` (`string`) *(optional)*: 
- `pid` (`integer`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 24,
  "method": "tools/call",
  "params": {
    "name": "kernel_ebpf_trace",
    "arguments": {
      "pid": 1,
      "event": "sample_value",
      "duration_seconds": 1
    }
  }
}
```

### Tool #25: `kernel_embedded_app_builder`
**Description:** Zero-dependency single-file reactive interactive micro-app generator  
**Parameter Schema:**
- `output` (`string`) *(optional)*: 
- `spec` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 25,
  "method": "tools/call",
  "params": {
    "name": "kernel_embedded_app_builder",
    "arguments": {
      "spec": "sample_value",
      "output": "sample_value"
    }
  }
}
```

### Tool #26: `kernel_evolve`
**Description:** Trigger nocturnal learning cycle, prune low-confidence memories  
**Parameter Schema:**
- `confidence_threshold` (`number`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 26,
  "method": "tools/call",
  "params": {
    "name": "kernel_evolve",
    "arguments": {
      "confidence_threshold": 1
    }
  }
}
```

### Tool #27: `kernel_formal_verify`
**Description:** Z3 SMT mathematical theorem prover — FSM deadlock freedom, ledger conservation  
**Parameter Schema:**
- `property` (`string`) *(required)*: 
- `spec` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 27,
  "method": "tools/call",
  "params": {
    "name": "kernel_formal_verify",
    "arguments": {
      "spec": "sample_value",
      "property": "sample_value"
    }
  }
}
```

### Tool #28: `kernel_git_time_machine`
**Description:** Versioned Git time-machine providing atomic multi-commit history and rollback  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `ref` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 28,
  "method": "tools/call",
  "params": {
    "name": "kernel_git_time_machine",
    "arguments": {
      "action": "sample_value",
      "ref": "sample_value"
    }
  }
}
```

### Tool #29: `kernel_github_gitlab_ci`
**Description:** Unified Git, GitHub CLI, GitLab CLI, and local act workflow evaluator  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `repo` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 29,
  "method": "tools/call",
  "params": {
    "name": "kernel_github_gitlab_ci",
    "arguments": {
      "action": "sample_value",
      "repo": "sample_value"
    }
  }
}
```

### Tool #30: `kernel_grand_audit`
**Description:** Grand system audit certificate and SHA-256 seal summarizing all components  
**Parameter Schema:**
- `output` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 30,
  "method": "tools/call",
  "params": {
    "name": "kernel_grand_audit",
    "arguments": {
      "output": "sample_value"
    }
  }
}
```

### Tool #31: `kernel_growth_audit`
**Description:** Core Web Vitals, schema.org JSON-LD, AEO/GEO conversion audit  
**Parameter Schema:**
- `url` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 31,
  "method": "tools/call",
  "params": {
    "name": "kernel_growth_audit",
    "arguments": {
      "url": "sample_value"
    }
  }
}
```

### Tool #32: `kernel_hook_shield`
**Description:** Atomic hook and binary self-healing shield continuously guarding lifecycle hooks  
**Parameter Schema:**
- `check` (`boolean`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 32,
  "method": "tools/call",
  "params": {
    "name": "kernel_hook_shield",
    "arguments": {
      "check": 1
    }
  }
}
```

### Tool #33: `kernel_hyprland_ipc`
**Description:** Hyprland Wayland compositor IPC: query windows, workspaces, dispatch commands  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `args` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 33,
  "method": "tools/call",
  "params": {
    "name": "kernel_hyprland_ipc",
    "arguments": {
      "action": "sample_value",
      "args": "sample_value"
    }
  }
}
```

### Tool #34: `kernel_incident_learn`
**Description:** Failure postmortem, counterfactual invariants, and memory logging  
**Parameter Schema:**
- `incident` (`string`) *(required)*: 
- `root_cause` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 34,
  "method": "tools/call",
  "params": {
    "name": "kernel_incident_learn",
    "arguments": {
      "incident": "sample_value",
      "root_cause": "sample_value"
    }
  }
}
```

### Tool #35: `kernel_index_workspace`
**Description:** Autonomous codebase and venture architecture indexer with zero RAM footprint  
**Parameter Schema:**
- `path` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 35,
  "method": "tools/call",
  "params": {
    "name": "kernel_index_workspace",
    "arguments": {
      "path": "sample_value"
    }
  }
}
```

### Tool #36: `kernel_kb_studio`
**Description:** Interactive Knowledge Base, SOP & Prompt Studio generator  
**Parameter Schema:**
- `output` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 36,
  "method": "tools/call",
  "params": {
    "name": "kernel_kb_studio",
    "arguments": {
      "output": "sample_value"
    }
  }
}
```

### Tool #37: `kernel_knowledge_base`
**Description:** SQLite knowledge_base_docs RAG retrieval, ingestion, and FTS5 semantic cache  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `content` (`string`) *(optional)*: 
- `query` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 37,
  "method": "tools/call",
  "params": {
    "name": "kernel_knowledge_base",
    "arguments": {
      "action": "sample_value",
      "query": "sample_value",
      "content": "sample_value"
    }
  }
}
```

### Tool #38: `kernel_lock_unlock_files`
**Description:** Acquire or release non-overlapping file ownership locks across parallel agents  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `agent_id` (`string`) *(optional)*: 
- `files` (`array`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 38,
  "method": "tools/call",
  "params": {
    "name": "kernel_lock_unlock_files",
    "arguments": {
      "action": "sample_value",
      "files": 1,
      "agent_id": "sample_value"
    }
  }
}
```

### Tool #39: `kernel_memory_brief`
**Description:** Hybrid FTS5 and department genome memory retrieval engine  
**Parameter Schema:**
- `limit` (`integer`) *(optional)*: 
- `query` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 39,
  "method": "tools/call",
  "params": {
    "name": "kernel_memory_brief",
    "arguments": {
      "query": "sample_value",
      "limit": 1
    }
  }
}
```

### Tool #40: `kernel_merge_fleet`
**Description:** Autonomous worktree conflict arbiter, non-overlapping lock verification  
**Parameter Schema:**
- `branches` (`array`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 40,
  "method": "tools/call",
  "params": {
    "name": "kernel_merge_fleet",
    "arguments": {
      "branches": 1
    }
  }
}
```

### Tool #41: `kernel_ml_oracle`
**Description:** LightGBM-based prediction on telemetry data: anomaly detection, latency forecast  
**Parameter Schema:**
- `data` (`array`) *(required)*: 
- `target` (`string`) *(required)*: 
- `task` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 41,
  "method": "tools/call",
  "params": {
    "name": "kernel_ml_oracle",
    "arguments": {
      "data": 1,
      "target": "sample_value",
      "task": "sample_value"
    }
  }
}
```

### Tool #42: `kernel_mobile_bridge`
**Description:** Push interactive ntfy notification cards to Android with one-tap HTTP action buttons  
**Parameter Schema:**
- `actions` (`array`) *(optional)*: 
- `message` (`string`) *(required)*: 
- `title` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 42,
  "method": "tools/call",
  "params": {
    "name": "kernel_mobile_bridge",
    "arguments": {
      "title": "sample_value",
      "message": "sample_value",
      "actions": 1
    }
  }
}
```

### Tool #43: `kernel_mod_router`
**Description:** Contextual @Tag router and prompt classifier across 30 specialized engineering mods  
**Parameter Schema:**
- `prompt` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 43,
  "method": "tools/call",
  "params": {
    "name": "kernel_mod_router",
    "arguments": {
      "prompt": "sample_value"
    }
  }
}
```

### Tool #44: `kernel_motion_studio`
**Description:** 60fps programmatic CSS/GSAP/canvas animation timeline generator  
**Parameter Schema:**
- `spec` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 44,
  "method": "tools/call",
  "params": {
    "name": "kernel_motion_studio",
    "arguments": {
      "spec": "sample_value"
    }
  }
}
```

### Tool #45: `kernel_orchestrate_dag`
**Description:** Multi-stage parallel DAG workflow compilation and execution across 16 subagent roles  
**Parameter Schema:**
- `workflow` (`object`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 45,
  "method": "tools/call",
  "params": {
    "name": "kernel_orchestrate_dag",
    "arguments": {
      "workflow": 1
    }
  }
}
```

### Tool #46: `kernel_peer_agent`
**Description:** Non-interactive subtask delegation across 7 installed peer coding engines  
**Parameter Schema:**
- `engine` (`string`) *(required)*: 
- `task` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 46,
  "method": "tools/call",
  "params": {
    "name": "kernel_peer_agent",
    "arguments": {
      "engine": "sample_value",
      "task": "sample_value"
    }
  }
}
```

### Tool #47: `kernel_plugin_manifest`
**Description:** Official PraXis plugin manifest packaging 76 MCP tools, 22 genomes, 16 presets  
**Parameter Schema:**
- `output` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 47,
  "method": "tools/call",
  "params": {
    "name": "kernel_plugin_manifest",
    "arguments": {
      "output": "sample_value"
    }
  }
}
```

### Tool #48: `kernel_product_validator`
**Description:** BMAD-METHOD product validation: market size, competition, moat, go-to-market score  
**Parameter Schema:**
- `idea` (`string`) *(required)*: 
- `market` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 48,
  "method": "tools/call",
  "params": {
    "name": "kernel_product_validator",
    "arguments": {
      "idea": "sample_value",
      "market": "sample_value"
    }
  }
}
```

### Tool #49: `kernel_prompt_compile`
**Description:** Meta-prompt compiler synthesizing target department agent frames in <5ms  
**Parameter Schema:**
- `context` (`string`) *(optional)*: 
- `target` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 49,
  "method": "tools/call",
  "params": {
    "name": "kernel_prompt_compile",
    "arguments": {
      "target": "sample_value",
      "context": "sample_value"
    }
  }
}
```

### Tool #50: `kernel_proof_of_done`
**Description:** 9-gate quality audit and immutable evidence recording  
**Parameter Schema:**
- `gates` (`array`) *(optional)*: 
- `project_root` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 50,
  "method": "tools/call",
  "params": {
    "name": "kernel_proof_of_done",
    "arguments": {
      "project_root": "sample_value",
      "gates": 1
    }
  }
}
```

### Tool #51: `kernel_publish_release`
**Description:** Compile release bundle with 9-Gate matrix, Z3 certificate, and changelog  
**Parameter Schema:**
- `notes` (`string`) *(optional)*: 
- `version` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 51,
  "method": "tools/call",
  "params": {
    "name": "kernel_publish_release",
    "arguments": {
      "version": "sample_value",
      "notes": "sample_value"
    }
  }
}
```

### Tool #52: `kernel_release_gate`
**Description:** SQLite atomic migration rollback, cross-OS, and offline safety check  
**Parameter Schema:**
- `version` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 52,
  "method": "tools/call",
  "params": {
    "name": "kernel_release_gate",
    "arguments": {
      "version": "sample_value"
    }
  }
}
```

### Tool #53: `kernel_revenue_ops`
**Description:** Revenue operations: Stripe/Paymob/Fawry webhook verification and entitlement sync  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `payload` (`object`) *(optional)*: 
- `provider` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 53,
  "method": "tools/call",
  "params": {
    "name": "kernel_revenue_ops",
    "arguments": {
      "provider": "sample_value",
      "action": "sample_value",
      "payload": 1
    }
  }
}
```

### Tool #54: `kernel_rollback`
**Description:** Rollback workspace to git checkpoint or snapshot directory  
**Parameter Schema:**
- `dry_run` (`boolean`) *(optional)*: 
- `ref` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 54,
  "method": "tools/call",
  "params": {
    "name": "kernel_rollback",
    "arguments": {
      "ref": "sample_value",
      "dry_run": 1
    }
  }
}
```

### Tool #55: `kernel_sandbox_exec`
**Description:** Subprocess isolated execution and AST syntax validation within <=64MB RAM and <=5s timeout  
**Parameter Schema:**
- `code` (`string`) *(required)*: 
- `lang` (`string`) *(optional)*: 
- `timeout` (`integer`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 55,
  "method": "tools/call",
  "params": {
    "name": "kernel_sandbox_exec",
    "arguments": {
      "code": "sample_value",
      "lang": "sample_value",
      "timeout": 1
    }
  }
}
```

### Tool #56: `kernel_seed_domains`
**Description:** Seed all 50 Layer 6 domain memory packs and auto-index discovered git repositories  
**Parameter Schema:**
- `domains` (`array`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 56,
  "method": "tools/call",
  "params": {
    "name": "kernel_seed_domains",
    "arguments": {
      "domains": 1
    }
  }
}
```

### Tool #57: `kernel_self_rewrite`
**Description:** Controlled self-modification with Z3 safety check — rewrites specified module  
**Parameter Schema:**
- `module` (`string`) *(required)*: 
- `patch` (`string`) *(required)*: 
- `verify` (`boolean`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 57,
  "method": "tools/call",
  "params": {
    "name": "kernel_self_rewrite",
    "arguments": {
      "module": "sample_value",
      "patch": "sample_value",
      "verify": 1
    }
  }
}
```

### Tool #58: `kernel_self_test`
**Description:** Master 76-point ecosystem self-test across WAL, MCP, skills, Z3, APE, and systemd in <150ms  
**Parameter Schema:**
- `verbose` (`boolean`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 58,
  "method": "tools/call",
  "params": {
    "name": "kernel_self_test",
    "arguments": {
      "verbose": 1
    }
  }
}
```

### Tool #59: `kernel_ship`
**Description:** Full-stack autonomous 15-stage shipping pipeline  
**Parameter Schema:**
- `dry_run` (`boolean`) *(optional)*: 
- `version` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 59,
  "method": "tools/call",
  "params": {
    "name": "kernel_ship",
    "arguments": {
      "version": "sample_value",
      "dry_run": 1
    }
  }
}
```

### Tool #60: `kernel_simulate`
**Description:** Gate #5: 10-worker concurrency, chaos resilience, 64MB RAM cap simulation  
**Parameter Schema:**
- `cmd` (`string`) *(required)*: 
- `workers` (`integer`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 60,
  "method": "tools/call",
  "params": {
    "name": "kernel_simulate",
    "arguments": {
      "cmd": "sample_value",
      "workers": 1
    }
  }
}
```

### Tool #61: `kernel_skill_pack_exporter`
**Description:** Deterministic packager converting domain packs and SOPs into portable SKILL.md bundles  
**Parameter Schema:**
- `packs` (`array`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 61,
  "method": "tools/call",
  "params": {
    "name": "kernel_skill_pack_exporter",
    "arguments": {
      "packs": 1
    }
  }
}
```

### Tool #62: `kernel_sop_engine`
**Description:** Queries SQLite sop_library for 30 core step-by-step checklists  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `query` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 62,
  "method": "tools/call",
  "params": {
    "name": "kernel_sop_engine",
    "arguments": {
      "action": "sample_value",
      "query": "sample_value"
    }
  }
}
```

### Tool #63: `kernel_spec_studio`
**Description:** Generate complete entity, WAL schema, IPC, and FSM specs  
**Parameter Schema:**
- `domain` (`string`) *(required)*: 
- `entities` (`array`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 63,
  "method": "tools/call",
  "params": {
    "name": "kernel_spec_studio",
    "arguments": {
      "domain": "sample_value",
      "entities": 1
    }
  }
}
```

### Tool #64: `kernel_stitch_design`
**Description:** Zero-slop prompt-to-UI/sheet/whiteboard/motion generator with WCAG AA compliance  
**Parameter Schema:**
- `prompt` (`string`) *(required)*: 
- `type` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 64,
  "method": "tools/call",
  "params": {
    "name": "kernel_stitch_design",
    "arguments": {
      "prompt": "sample_value",
      "type": "sample_value"
    }
  }
}
```

### Tool #65: `kernel_supply_chain_audit`
**Description:** Fast package manifest & dependency scanner for zero wildcards, HTTPS, <=64MB RAM  
**Parameter Schema:**
- `path` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 65,
  "method": "tools/call",
  "params": {
    "name": "kernel_supply_chain_audit",
    "arguments": {
      "path": "sample_value"
    }
  }
}
```

### Tool #66: `kernel_sync_vault`
**Description:** Unified knowledge vault synchronizer indexing 4,376+ skills into FTS5 semantic cache  
**Parameter Schema:**
- `force` (`boolean`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 66,
  "method": "tools/call",
  "params": {
    "name": "kernel_sync_vault",
    "arguments": {
      "force": 1
    }
  }
}
```

### Tool #67: `kernel_system_hardening`
**Description:** Hardware, dual-GPU, Broadwell i7-5500U, and ZRAM system hardening audit and fix  
**Parameter Schema:**
- `fix` (`boolean`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 67,
  "method": "tools/call",
  "params": {
    "name": "kernel_system_hardening",
    "arguments": {
      "fix": 1
    }
  }
}
```

### Tool #68: `kernel_systemd_daemon`
**Description:** Manage praxis-aegis.service and praxis-command.service lifecycle  
**Parameter Schema:**
- `action` (`string`) *(required)*: 
- `service` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 68,
  "method": "tools/call",
  "params": {
    "name": "kernel_systemd_daemon",
    "arguments": {
      "action": "sample_value",
      "service": "sample_value"
    }
  }
}
```

### Tool #69: `kernel_telemetry_observability`
**Description:** High-resolution sub-millisecond execution latency and peak RAM footprint recorder  
**Parameter Schema:**
- `duration_ms` (`number`) *(optional)*: 
- `event` (`string`) *(required)*: 
- `ram_mb` (`number`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 69,
  "method": "tools/call",
  "params": {
    "name": "kernel_telemetry_observability",
    "arguments": {
      "event": "sample_value",
      "duration_ms": 1,
      "ram_mb": 1
    }
  }
}
```

### Tool #70: `kernel_time_travel_ui`
**Description:** Git time-machine and rollback explorer HTML app generator  
**Parameter Schema:**
- `output` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 70,
  "method": "tools/call",
  "params": {
    "name": "kernel_time_travel_ui",
    "arguments": {
      "output": "sample_value"
    }
  }
}
```

### Tool #71: `kernel_tool_search`
**Description:** Capability search across all 76 tools, 24 bridges, 7 peer agents in <2ms  
**Parameter Schema:**
- `limit` (`integer`) *(optional)*: 
- `query` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 71,
  "method": "tools/call",
  "params": {
    "name": "kernel_tool_search",
    "arguments": {
      "query": "sample_value",
      "limit": 1
    }
  }
}
```

### Tool #72: `kernel_tournament`
**Description:** 4-axis counterfactual architecture tournament ranking  
**Parameter Schema:**
- `candidates` (`array`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 72,
  "method": "tools/call",
  "params": {
    "name": "kernel_tournament",
    "arguments": {
      "candidates": 1
    }
  }
}
```

### Tool #73: `kernel_walkthrough`
**Description:** Ambient markdown walkthrough briefings for human pair programmers  
**Parameter Schema:**
- `topic` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 73,
  "method": "tools/call",
  "params": {
    "name": "kernel_walkthrough",
    "arguments": {
      "topic": "sample_value"
    }
  }
}
```

### Tool #74: `kernel_wasm_tauri_build`
**Description:** Build WebAssembly modules and Tauri v2 desktop/mobile apps  
**Parameter Schema:**
- `output` (`string`) *(optional)*: 
- `src` (`string`) *(required)*: 
- `target` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 74,
  "method": "tools/call",
  "params": {
    "name": "kernel_wasm_tauri_build",
    "arguments": {
      "src": "sample_value",
      "target": "sample_value",
      "output": "sample_value"
    }
  }
}
```

### Tool #75: `kernel_webchat_query`
**Description:** Query 3-tier logged-in web AI chat platforms across 8 platform adapters  
**Parameter Schema:**
- `platform` (`string`) *(required)*: 
- `prompt` (`string`) *(required)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 75,
  "method": "tools/call",
  "params": {
    "name": "kernel_webchat_query",
    "arguments": {
      "platform": "sample_value",
      "prompt": "sample_value"
    }
  }
}
```

### Tool #76: `kernel_workspace_sync`
**Description:** Autonomous multi-worktree git branch synchronization and lock reconciliation  
**Parameter Schema:**
- `strategy` (`string`) *(optional)*: 
**JSON-RPC 2.0 Stdio Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 76,
  "method": "tools/call",
  "params": {
    "name": "kernel_workspace_sync",
    "arguments": {
      "strategy": "sample_value"
    }
  }
}
```

---

## Section 3: Dual-Sync SQLite WAL Architecture & All 20 Database Tables

PraXis OS operates a zero-lock, high-concurrency storage substrate using SQLite in Write-Ahead Logging (`WAL`) mode.
Primary database persistence is held at `~/.gemini/config/memory/praxis_os.db` with dual-sync fallback to `~/.cache/praxis/praxis_os.db`.

### 3.1 Pragma Configurations
```sql
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
PRAGMA busy_timeout=5000;
PRAGMA cache_size=-64000;
PRAGMA temp_store=MEMORY;
```

### 3.2 Canonical Table Specifications

#### Table: `missions`
**Columns:**
- `id TEXT PRIMARY KEY`
- `objective TEXT`
- `autonomy_level INTEGER DEFAULT 4`
- `priority_score REAL`
- `decision_policy TEXT`
- `status TEXT DEFAULT 'ACTIVE'`
- `yaml_path TEXT`
- `created_at REAL`
- *...and 2 additional columns*

#### Table: `memory_records`
**Columns:**
- `id TEXT PRIMARY KEY`
- `layer TEXT`
- `event_type TEXT`
- `mission_id TEXT`
- `summary TEXT`
- `root_cause TEXT`
- `fix_or_pattern TEXT`
- `counterfactual_rejected TEXT`
- *...and 6 additional columns*

#### Table: `world_model_edges`
**Columns:**
- `source_node TEXT`
- `relation TEXT`
- `target_node TEXT`
- `repo_path TEXT`
- `weight REAL DEFAULT 1.0`
- `updated_at REAL`
- `relation`
- `target_node)`

#### Table: `evidence_store`
**Columns:**
- `id TEXT PRIMARY KEY`
- `mission_id TEXT`
- `repo_path TEXT`
- `gates_json TEXT`
- `status TEXT DEFAULT 'PASSED'`
- `confidence_score REAL DEFAULT 0.98`
- `rollback_ref TEXT`
- `created_at REAL`

#### Table: `evaluation_metrics`
**Columns:**
- `metric_name TEXT PRIMARY KEY`
- `value REAL`
- `runs INTEGER DEFAULT 1`
- `updated_at REAL`

#### Table: `blackboard`
**Columns:**
- `workstream TEXT PRIMARY KEY`
- `status TEXT`
- `owner_agent TEXT`
- `blocker TEXT`
- `requested_input TEXT`
- `evidence_links TEXT`
- `updated_at REAL`

#### Table: `strategies`
**Columns:**
- `id TEXT PRIMARY KEY`
- `domain TEXT`
- `variant_id TEXT`
- `steps_json TEXT`
- `runs INTEGER DEFAULT 1`
- `avg_value_score REAL DEFAULT 0.0`
- `promoted INTEGER DEFAULT 0`
- `updated_at REAL`

#### Table: `benchmarks`
**Columns:**
- `id TEXT PRIMARY KEY`
- `suite_name TEXT`
- `score REAL`
- `details_json TEXT`
- `updated_at REAL`

#### Table: `budget_ledger`
**Columns:**
- `entry_key TEXT PRIMARY KEY`
- `value REAL`
- `description TEXT`
- `updated_at REAL`

#### Table: `file_ownership_locks`
**Columns:**
- `file_path TEXT PRIMARY KEY`
- `owner_agent TEXT`
- `mission_id TEXT`
- `worktree_path TEXT`
- `locked_at TEXT`

#### Table: `sop_library`
**Columns:**
- `sop_id TEXT PRIMARY KEY`
- `category TEXT`
- `title TEXT`
- `trigger_keywords TEXT`
- `steps_json TEXT`
- `verification_gate TEXT`
- `updated_at TEXT`

#### Table: `cowork_sessions`
**Columns:**
- `session_id TEXT PRIMARY KEY`
- `title TEXT`
- `mode TEXT`
- `active_artifacts_json TEXT`
- `annotations_json TEXT`
- `shared_state_json TEXT`
- `updated_at TEXT`

#### Table: `dag_workflows`
**Columns:**
- `id TEXT PRIMARY KEY`
- `mission_id TEXT`
- `stages_json TEXT`
- `status TEXT DEFAULT 'PENDING'`
- `created_at REAL`
- `updated_at REAL`

#### Table: `knowledge_base_docs`
**Columns:**
- `id TEXT PRIMARY KEY`
- `title TEXT`
- `source TEXT`
- `category TEXT`
- `content TEXT`
- `tags TEXT`
- `created_at REAL`
- `updated_at REAL`

#### Table: `prompt_templates`
**Columns:**
- `template_id TEXT PRIMARY KEY`
- `preset TEXT`
- `target_agent TEXT`
- `system_frame TEXT`
- `verification_checklist TEXT`
- `updated_at TEXT`

#### Table: `telemetry_events`
**Columns:**
- `event_id TEXT PRIMARY KEY`
- `subsystem TEXT`
- `latency_ms REAL`
- `ram_mb REAL`
- `status TEXT`
- `recorded_at TEXT`
- `event_type TEXT`
- `payload_json TEXT DEFAULT '{}'`
- *...and 3 additional columns*

#### Table: `vault_skills_fts`
**Columns:**
- `name`
- `description`
- `path UNINDEXED`
- `keywords`

#### Table: `fts_knowledge`
**Columns:**
- `title`
- `content`
- `tags`
- `content='knowledge_base_docs'`
- `content_rowid='rowid'`

#### Table: `fts_memory`
**Columns:**
- `summary`
- `root_cause`
- `fix_or_pattern`
- `content='memory_records'`
- `content_rowid='rowid'`

#### Table: `fts_sop`
**Columns:**
- `title`
- `trigger_keywords`
- `steps_json`
- `content='sop_library'`
- `content_rowid='rowid'`

#### Table: `capability_slots`
**Columns:**
- `slot_id INTEGER PRIMARY KEY`
- `domain TEXT NOT NULL`
- `mode TEXT DEFAULT 'auto'`
- `pinned_adapter_id TEXT DEFAULT ''`
- `active_adapter_id TEXT DEFAULT ''`
- `detected_adapters_json TEXT DEFAULT '[]'`
- `hook_injected INTEGER DEFAULT 1`
- `enforcement_status TEXT DEFAULT 'ACTIVE'`
- *...and 1 additional columns*

#### Table: `notebooks`
**Columns:**
- `id TEXT PRIMARY KEY`
- `title TEXT NOT NULL`
- `kind TEXT DEFAULT 'notebook'`
- `mission_id TEXT DEFAULT ''`
- `cells_json TEXT DEFAULT '[]'`
- `tags TEXT DEFAULT ''`
- `created_at REAL`
- `updated_at REAL`

#### Table: `knowledge_items`
**Columns:**
- `id TEXT PRIMARY KEY`
- `notebook_id TEXT DEFAULT ''`
- `kind TEXT NOT NULL`
- `title TEXT NOT NULL`
- `content TEXT DEFAULT ''`
- `source TEXT DEFAULT ''`
- `tags TEXT DEFAULT ''`
- `metadata_json TEXT DEFAULT '{}'`
- *...and 2 additional columns*

#### Table: `fts_knowledge_items`
**Columns:**
- `title`
- `content`
- `tags`
- `kind`
- `content='knowledge_items'`
- `content_rowid='rowid'`

#### Table: `undo_snapshots`
**Columns:**
- `id TEXT PRIMARY KEY`
- `mission_id TEXT NOT NULL`
- `label TEXT DEFAULT ''`
- `git_ref TEXT DEFAULT ''`
- `worktree_path TEXT DEFAULT ''`
- `db_checkpoint_json TEXT DEFAULT '{}'`
- `restored INTEGER DEFAULT 0`
- `created_at REAL`

#### Table: `scheduled_automations`
**Columns:**
- `id TEXT PRIMARY KEY`
- `name TEXT NOT NULL`
- `trigger_type TEXT NOT NULL`
- `trigger_expr TEXT NOT NULL`
- `mission_template TEXT DEFAULT ''`
- `enabled INTEGER DEFAULT 1`
- `last_run_at REAL DEFAULT 0.0`
- `last_status TEXT DEFAULT 'READY'`
- *...and 3 additional columns*

#### Table: `ecosystem_items`
**Columns:**
- `id TEXT PRIMARY KEY`
- `category TEXT NOT NULL`
- `name TEXT NOT NULL`
- `enabled INTEGER DEFAULT 1`
- `config_json TEXT DEFAULT '{}'`
- `status TEXT DEFAULT 'ACTIVE'`
- `created_at REAL`
- `updated_at REAL`

#### Table: `system_settings`
**Columns:**
- `key TEXT PRIMARY KEY`
- `value TEXT NOT NULL`
- `updated_at REAL`

#### Table: `factory_runs`
**Columns:**
- `id TEXT PRIMARY KEY`
- `title TEXT NOT NULL`
- `intent TEXT NOT NULL`
- `repo_url TEXT DEFAULT ''`
- `workspace_path TEXT NOT NULL`
- `branch_name TEXT NOT NULL`
- `stage TEXT NOT NULL DEFAULT 'plan'`
- `status TEXT NOT NULL DEFAULT 'awaiting_approval'`
- *...and 12 additional columns*

#### Table: `factory_steps`
**Columns:**
- `id TEXT PRIMARY KEY`
- `run_id TEXT NOT NULL`
- `step_index INTEGER NOT NULL`
- `stage TEXT NOT NULL`
- `title TEXT NOT NULL`
- `status TEXT NOT NULL DEFAULT 'pending'`
- `detail TEXT DEFAULT ''`
- `output_log TEXT DEFAULT ''`
- *...and 2 additional columns*

#### Table: `factory_artifacts`
**Columns:**
- `id TEXT PRIMARY KEY`
- `run_id TEXT NOT NULL`
- `kind TEXT NOT NULL`
- `path TEXT NOT NULL`
- `summary TEXT DEFAULT ''`
- `created_at REAL`

#### Table: `organizations`
**Columns:**
- `id TEXT PRIMARY KEY`
- `parent_org_id TEXT DEFAULT NULL`
- `org_type TEXT NOT NULL DEFAULT 'mother'`
- `slug TEXT UNIQUE NOT NULL`
- `name TEXT NOT NULL`
- `description TEXT DEFAULT ''`
- `legal_entity TEXT DEFAULT ''`
- `domain TEXT DEFAULT ''`
- *...and 7 additional columns*

#### Table: `org_relationships`
**Columns:**
- `id TEXT PRIMARY KEY`
- `source_org_id TEXT NOT NULL`
- `target_org_id TEXT NOT NULL`
- `relation_type TEXT NOT NULL DEFAULT 'sister_of'`
- `notes TEXT DEFAULT ''`
- `created_at REAL`

#### Table: `brands`
**Columns:**
- `id TEXT PRIMARY KEY`
- `org_id TEXT NOT NULL`
- `slug TEXT UNIQUE NOT NULL`
- `name TEXT NOT NULL`
- `tagline TEXT DEFAULT ''`
- `logo_svg TEXT DEFAULT ''`
- `primary_color TEXT DEFAULT '#00F0FF'`
- `accent_color TEXT DEFAULT '#3BA1E3'`
- *...and 6 additional columns*

#### Table: `workspace_members`
**Columns:**
- `id TEXT PRIMARY KEY`
- `display_name TEXT NOT NULL`
- `handle TEXT NOT NULL`
- `email TEXT DEFAULT ''`
- `github_username TEXT DEFAULT ''`
- `role TEXT NOT NULL DEFAULT 'owner'`
- `scope_type TEXT NOT NULL DEFAULT 'global'`
- `scope_id TEXT DEFAULT ''`
- *...and 3 additional columns*

#### Table: `org_memberships`
**Columns:**
- `id TEXT PRIMARY KEY`
- `member_id TEXT NOT NULL`
- `org_id TEXT NOT NULL`
- `brand_id TEXT DEFAULT ''`
- `role TEXT NOT NULL DEFAULT 'engineer'`
- `created_at REAL`

#### Table: `portfolio_audit_log`
**Columns:**
- `id TEXT PRIMARY KEY`
- `actor_id TEXT NOT NULL`
- `actor_name TEXT DEFAULT ''`
- `action TEXT NOT NULL`
- `entity_type TEXT NOT NULL`
- `entity_id TEXT NOT NULL`
- `org_id TEXT DEFAULT ''`
- `brand_id TEXT DEFAULT ''`
- *...and 3 additional columns*

#### Table: `clarifying_questions`
**Columns:**
- `id INTEGER PRIMARY KEY AUTOINCREMENT`
- `question TEXT NOT NULL`
- `status TEXT NOT NULL DEFAULT 'pending'`
- `answer TEXT`
- `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`
- `updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`

#### Table: `deployments`
**Columns:**
- `id TEXT PRIMARY KEY`
- `project_id TEXT NOT NULL`
- `provider TEXT NOT NULL`
- `target_url TEXT DEFAULT ''`
- `status TEXT NOT NULL DEFAULT 'pending'`
- `log_excerpt TEXT DEFAULT ''`
- `created_at REAL`

---

## Section 4: 22 Subagent Genomes & 10 Peer Coding Engines

PraXis Forge provisions autonomous micro-agents adhering strictly to the **<= 64MB RAM ceiling**
and isolated Git worktree concurrency.

### 4.1 Subagent Genomes Roster

| # | Genome Identifier | Primary Role | Memory Ceiling | Core Tools & Capabilities |
| :- | :--- | :--- | :--- | :--- |
| 01 | `architect-planner` | Decomposes features into zero-bloat YAGNI specs | 64 MB | core-kernel |
| 02 | `customer-support-simulator` | Simulates real customer support interactions for QA and training | 32 MB | core-kernel |
| 03 | `decision-solver` | Combinatorial, logic, scheduling, SAT, and NP-hard constraint satisfaction | 64 MB | core-kernel |
| 04 | `devops-sre-watchdog` | Systemd, ZRAM, telemetry, and incident response | 64 MB | core-kernel |
| 05 | `embedded-app-crafter` | High-performance interactive mini-apps with zero external dependencies | 64 MB | core-kernel |
| 06 | `free-ai-council-reviewer` | Zero-credit external multi-AI code review and adversarial challenge | 32 MB | core-kernel |
| 07 | `frontend-implementer` | High-craft accessible web interfaces with zero slop | 64 MB | core-kernel |
| 08 | `goldfish-reviewer` | Strict anti-slop, YAGNI, and architectural drift reviewer | 32 MB | core-kernel |
| 09 | `growth-seo-aeo-architect` | SEO, AEO, GEO, and AI engine discoverability | 32 MB | core-kernel |
| 10 | `gui-browser-operator` | Desktop automation and multi-tier browser operator | 64 MB | core-kernel |
| 11 | `legal-compliance-auditor` | SPDX license, GDPR/PDPL compliance, and zero-GPL enforcement | 32 MB | core-kernel |
| 12 | `merge-arbiter` | Predict and resolve file/semantic conflicts across parallel worktrees | 64 MB | core-kernel |
| 13 | `monetization-billing-engineer` | Stripe, Paymob, Fawry, and LemonSqueezy billing integration | 64 MB | core-kernel |
| 14 | `product-discovery-strategist` | Opportunity engine and ROI prioritization | 64 MB | core-kernel |
| 15 | `product-market-analyst` | Market sizing, competitive analysis, and monetization strategy | 32 MB | core-kernel |
| 16 | `qa-fuzzer-security-worker` | Parallel property-based fuzzing and SAST/secret scans | 64 MB | core-kernel |
| 17 | `red-team-adversary` | Actively attacks implementations for race conditions and auth bypass | 64 MB | core-kernel |
| 18 | `self-improvement-learner` | Causal attribution and counterfactual memory evolution | 32 MB | core-kernel |
| 19 | `systems-architect` | Ultra-low-RAM, cross-OS backend and systems engineer | 64 MB | core-kernel |
| 20 | `systems-backend-worker` | Builds ultra-low-RAM, cross-OS backend/systems code | 64 MB | core-kernel |
| 21 | `ui-frontend-worker` | High-craft zero-slop UI/UX implementation | 64 MB | core-kernel |
| 22 | `verification-redteam` | Parallel property-based fuzzing, vulnerability scanning, and adversarial testing | 64 MB | core-kernel |

### 4.2 Peer Coding Engines

PraXis coordinates 11 local peer coding engines using non-overlapping worktree locks and AST arbitrage:

| Engine Name | Binary | Execution Mode | Worktree Isolation Protocol |
| :--- | :--- | :--- | :--- |
| **agy** | `agy` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/agy` |
| **aider** | `aider` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/aider` |
| **claude** | `claude` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/claude` |
| **cline** | `cline` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/cline` |
| **codex** | `codex` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/codex` |
| **goose** | `goose` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/goose` |
| **hermes** | `hermes` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/hermes` |
| **mini-swe-agent** | `sweagent` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/mini-swe-agent` |
| **open-interpreter** | `interpreter` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/open-interpreter` |
| **opencode** | `opencode` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/opencode` |
| **openhands** | `openhands` | CLI | Dedicated worktree: `~/.cache/praxis/worktrees/openhands` |

---

## Section 5: The 12-Gate Proof-of-Done & 3 Z3 SMT Theorems

The PraXis Sentinel audit engine enforces a zero-shortcut mathematical guarantee on all deliverables.

### 5.1 The 12 Canonical Proof-of-Done Gates

| Gate | Name | Passing Metric | Failure Condition | Verification Engine |
| :--- | :--- | :--- | :--- | :--- |
| **Gate 1** | Specification | 9 required documents verified | Missing `MISSION.yaml`, `SPEC.md`, or memory-bank | SpecKit AST |
| **Gate 2** | Architecture | Decoupling score >= 94.0 | Circular dependency cycle detected | Tarjan SCC Analyzer |
| **Gate 3** | Code Quality | 0 ruff errors, 100% docstrings | Syntax error or missing type annotations | Ruff + AST Parser |
| **Gate 4** | Formal Verification | 3/3 Z3 SMT theorems verified | Z3 model finds counterexample | Z3 SMT Prover (v5.3.3) |
| **Gate 5** | Chaos Simulation | 100 concurrent requests, peak RAM <= 64MB | HTTP timeout or RAM > 64MB | Multi-thread stress engine |
| **Gate 6** | Browser & UI | WCAG 2.1 AA compliant, payload <= 100KB | Contrast violation or brand word leak | Color contrast analyzer |
| **Gate 7** | Performance | CLI startup < 100ms, import < 10ms | Latency budget exceeded | HardwareProfiler |
| **Gate 8** | Security & Supply Chain | 0 secrets, zero wildcard dependencies | Hardcoded secret or unpinned dep | Gitleaks + AstGrep |
| **Gate 9** | Release Production | Clean semver, CHANGELOG, valid APK | Missing classes.dex or uncommitted diff | Zipfile APK Validator |
| **Gate 10** | Monetization Integrity | HMAC-SHA256 signature round-trip | Signature mismatch or invalid license | Crypto HMAC engine |
| **Gate 11** | Legal & Privacy | Apache-2.0, GDPR, Egyptian PDPL 151/2020 | Missing license or privacy statement | SPDX Legal Linter |
| **Gate 12** | 60s Buyer Onboarding | Complete product synthesis in < 60s | Synthesis failure or timeout | ProductSynthesizer |

### 5.2 Z3 SMT Formal Mathematical Invariants

1. **State Machine Deadlock Freedom:**
   - *Invariant:* Topological ordering of finite state machine ranks guarantees no cyclic transitions.
   - *Formula:* `∀ (s_i, s_j) ∈ E, Rank(s_i) < Rank(s_j) ∧ Cycle_Counterexample == UNSAT`
2. **Double-Entry Financial Balance Conservation:**
   - *Invariant:* Every monetary transaction conserves gross ledger balance without fractional penny leaks.
   - *Formula:* `subtotal + tax - net - commission - discount == 0 ∧ (diff != 0) == UNSAT`
3. **Idempotent Synchronization Invariant:**
   - *Invariant:* Reapplying any state synchronization operation N times yields identical state to applying once.
   - *Formula:* `apply_op(apply_op(s, op), op) == apply_op(s, op) ∧ applied_count(op) == 1`

---

## Section 6: 16 Domain Cartridges, 24 App Bridges & Bifrost Fabric

### 6.1 The 16 Domain Cartridges

| Cartridge ID | Domain Title | Core Entity Tables | Z3 Formal Invariants | Localization |
| :--- | :--- | :--- | :--- | :--- |
| `ai-swarm` | AI Swarm Autonomous Multi-Agent Fleet Coordinator | `swarm_agents, blackboard_messages, swarm_consensus` | tier >= 0; tier <= 4 | ar-EG / en-US |
| `awanon` | Awanon Egyptian Real Estate CRM & Deal Funnel | `properties, leads, deals` | commission_egp == deal_value_egp * commission_rate; budget_max >= 0.0 | ar-EG / en-US |
| `content-funnel` | Multilingual SEO & AEO Content Strategy Pipeline | `content_briefs, articles, aeo_citations` | search_volume >= 0; readability_score >= 0.0 | ar-EG / en-US |
| `dag-orchestrator` | DAG Orchestrator Deterministic Topological Task Engine | `dag_definitions, dag_tasks, dag_runs` | concurrency >= 1; concurrency <= 32 | ar-EG / en-US |
| `data-sheet` | DataSheet Reactive In-Browser Offline Grid & Formula Engine | `worksheets, cells, named_ranges` | col_count >= 1; row_count >= 1 | ar-EG / en-US |
| `flocafe` | FloCafe Roast Batch & Coffee Inventory Tracker | `roast_batches, bean_inventory, depletion_logs` | roasted_weight_kg <= green_weight_kg; qty_kg >= 0.0 | ar-EG / en-US |
| `interactive-app` | InteractiveApp Zero-Bloat Reactive Micro-App Simulator | `app_instances, reactive_signals, computed_derivations` | payload_kb <= 100.0; payload_kb >= 20.0 | ar-EG / en-US |
| `knowledge-rag` | KnowledgeVault Hybrid BM25 & Dense Vector Retrieval | `kb_documents, doc_embeddings, query_logs` | dim in (128, 384, 512, 768); latency_ms >= 0.0 | ar-EG / en-US |
| `motion-studio` | MotionStudio SVG Timeline & Keyframe Animation Studio | `animation_projects, timeline_tracks, keyframes` | fps in (24, 30, 60, 120); duration_sec > 0.0 | ar-EG / en-US |
| `n8n` | n8n Autonomous Workflow & Webhook Automation Hub | `workflows, executions, node_logs` | duration_ms >= 0.0; active in (0, 1) | ar-EG / en-US |
| `odoo` | Odoo Egyptian ERP & Payroll Suite (Law 30/2023) | `employees, payroll_runs, tax_slabs` | taxable_salary == gross_salary - exemptions; total_gross >= total_tax + total_social_ins | ar-EG / en-US |
| `orderix` | Orderix Table Management & Split-Bill Engine | `dining_tables, table_orders, bill_splits` | subtotal + tax + service == net; capacity >= 1 | ar-EG / en-US |
| `osint-gov` | OSINT Public Registry & Open Governance Auditor | `public_records, entities_tracked, compliance_audits` | score >= 0.0; score <= 1.0 | ar-EG / en-US |
| `stitch-cowork` | Stitch Real-Time Collaborative Canvas & Shared Workspace | `canvas_rooms, elements, crdt_operations` | width >= 0.0; height >= 0.0 | ar-EG / en-US |
| `walify` | Walify Dual-Currency Sovereign Wallet & Split Ledger | `accounts, ledger_entries, fx_rates` | balance - hold_amount >= 0.0; amount > 0.0 | ar-EG / en-US |
| `woocommerce` | WooCommerce Headless Store & Inventory Sync Bridge | `catalog_products, sync_events, webhooks_received` | stock_qty >= 0; price >= 0.0 | ar-EG / en-US |

### 6.2 The Canonical 24 Application Bridges

PraXis OS bridges 24 external enterprise platforms via real REST/RPC adapters in `praxis_os/tool_implementations.py`:

01. **{'name': 'duckdb', 'binary': 'duckdb', 'category': 'database'}**: Enterprise bidirectional synchronization and live data bridge.
02. **{'name': 'visidata', 'binary': 'vd', 'category': 'data_analysis'}**: Enterprise bidirectional synchronization and live data bridge.
03. **{'name': 'harlequin', 'binary': 'harlequin', 'category': 'database_tui'}**: Enterprise bidirectional synchronization and live data bridge.
04. **{'name': 'mmdc', 'binary': 'mmdc', 'category': 'diagramming'}**: Enterprise bidirectional synchronization and live data bridge.
05. **{'name': 'excalidraw-cli', 'binary': 'excalidraw-cli', 'category': 'diagramming'}**: Enterprise bidirectional synchronization and live data bridge.
06. **{'name': 'vtracer', 'binary': 'vtracer', 'category': 'vector_graphics'}**: Enterprise bidirectional synchronization and live data bridge.
07. **{'name': 'dbhub', 'binary': 'dbhub', 'category': 'database'}**: Enterprise bidirectional synchronization and live data bridge.
08. **{'name': 'ast-grep', 'binary': 'sg', 'category': 'ast_analysis'}**: Enterprise bidirectional synchronization and live data bridge.
09. **{'name': 'hyperfine', 'binary': 'hyperfine', 'category': 'benchmarking'}**: Enterprise bidirectional synchronization and live data bridge.
10. **{'name': 'oha', 'binary': 'oha', 'category': 'http_benchmarking'}**: Enterprise bidirectional synchronization and live data bridge.
11. **{'name': 'hurl', 'binary': 'hurl', 'category': 'http_testing'}**: Enterprise bidirectional synchronization and live data bridge.
12. **{'name': 'lazygit', 'binary': 'lazygit', 'category': 'git_tui'}**: Enterprise bidirectional synchronization and live data bridge.
13. **{'name': 'mise', 'binary': 'mise', 'category': 'tool_manager'}**: Enterprise bidirectional synchronization and live data bridge.
14. **{'name': 'distrobox', 'binary': 'distrobox', 'category': 'containers'}**: Enterprise bidirectional synchronization and live data bridge.
15. **{'name': 'localsend', 'binary': 'localsend', 'category': 'file_sharing'}**: Enterprise bidirectional synchronization and live data bridge.
16. **{'name': 'blender', 'binary': 'blender', 'category': '3d_modeling'}**: Enterprise bidirectional synchronization and live data bridge.
17. **{'name': 'penpot', 'binary': 'penpot', 'category': 'ui_design'}**: Enterprise bidirectional synchronization and live data bridge.
18. **{'name': 'ffmpeg', 'binary': 'ffmpeg', 'category': 'multimedia'}**: Enterprise bidirectional synchronization and live data bridge.
19. **{'name': 'graphviz', 'binary': 'dot', 'category': 'graph_viz'}**: Enterprise bidirectional synchronization and live data bridge.
20. **{'name': 'jq', 'binary': 'jq', 'category': 'json_parser'}**: Enterprise bidirectional synchronization and live data bridge.
21. **{'name': 'yq', 'binary': 'yq', 'category': 'yaml_parser'}**: Enterprise bidirectional synchronization and live data bridge.
22. **{'name': 'ripgrep', 'binary': 'rg', 'category': 'search'}**: Enterprise bidirectional synchronization and live data bridge.
23. **{'name': 'fd', 'binary': 'fd', 'category': 'file_find'}**: Enterprise bidirectional synchronization and live data bridge.
24. **{'name': 'bat', 'binary': 'bat', 'category': 'syntax_highlighting'}**: Enterprise bidirectional synchronization and live data bridge.

### 6.3 Bifrost Multi-Tier Routing Fabric

- **Tier 0:** Zero-Token Local Non-LLM AI (Z3 v5.3.3, OR-Tools, LightGBM, whisper.cpp)
- **Tier 1 (10 Permanent Free Cloud APIs):**
  - **Google AI Studio**: Model `gemini-2.5-flash` via `GEMINI_API_KEY`
  - **GroqCloud**: Model `llama-3.3-70b-versatile` via `GROQ_API_KEY`
  - **Mistral Studio**: Model `codestral-latest` via `MISTRAL_API_KEY`
  - **Cerebras Inference**: Model `llama-3.3-70b` via `CEREBRAS_API_KEY`
  - **Cloudflare Workers AI**: Model `@cf/meta/llama-3.1-8b-instruct` via `CLOUDFLARE_API_KEY`
  - **OpenRouter Free Pool**: Model `qwen/qwen-2.5-coder-32b-instruct:free` via `OPENROUTER_API_KEY`
  - **GitHub Models**: Model `gpt-4o-mini` via `GITHUB_TOKEN`
  - **NVIDIA NIM**: Model `meta/llama-3.1-70b-instruct` via `NVIDIA_API_KEY`
  - **SambaNova Cloud**: Model `Qwen2.5-Coder-32B-Instruct` via `SAMBANOVA_API_KEY`
  - **Cohere Trial**: Model `command-r-plus-08-2024` via `COHERE_API_KEY`
- **Tier 2 (12 Logged-In WebChat Platforms via CDP :9222 & Cookie Vault):**
  - `gemini-argon`
  - `qwen-chat`
  - `deepseek-chat`
  - `glm-chat`
  - `kimi-moonshot`
  - `mistral-le-chat`
  - `chatgpt-web`
  - `claude-web`
  - `perplexity-web`
  - `poe-web`
  - `huggingchat`
  - `google-ai-studio-web`

---

## Section 7: PraXis Command Cockpit, Desktop Shell & Mobile Operations Guide

### 7.1 Command Cockpit Web Suite Architecture (`command_cockpit.html`)

The primary human interface is served at `http://127.0.0.1:8420/` via `frontend/dist/index.html`.
It provides a dual-experience interface optimized for both zero-distraction focus and deep engineering introspection:

#### 1. Calm Focus Mode (Default View, `ui_mode == 'focus'`)
- **Zero Telemetry Jargon:** Internal metrics, SMT theorem names, and gate IDs are hidden from the primary view to keep the workspace calm and human-first.
- **3-Zone Layout:**
  - **Left Sidebar:** Active Projects list (`#projectsList`), Recent Tasks (`#tasksList`), Phone Pairing status indicator (`#pairStatusPill`), strict language switcher (`English` / `العربية`), and Setup Wizard launcher.
  - **Center Workspace:**
    - **Prompt Bar:** Inviting natural-language intent input (`#promptInput`).
    - **Visual Starter Gallery:** 4 direct product templates:
      1. *Build a Web App* (`preset: modern-web`, `cartridge: saas-growth`)
      2. *Fix an Existing Repo* (`preset: bug-fix`, `cartridge: refactor-clean`)
      3. *Build a POS / Store* (`preset: pos-ecommerce`, `cartridge: retail-pos`)
      4. *Automate a Workflow* (`preset: workflow-automation`, `cartridge: devops-sre`)
    - **3-Level Autonomy Control:** Segmented slider (`Ask Me First` | `Balanced` [default] | `Full Autopilot`).
    - **4-Step Plain-Language Live Stepper:** Real-time translation of SSE events into human stages (`1. Planning` → `2. Building` → `3. Checking Quality` → `4. Ready to Preview`).
    - **Plain-Language Error Doctor Banner:** Surfaced automatically on build/gate errors with a 1-click **Fix Automatically** button (`POST /api/doctor/fix`), concealing raw stack traces.
    - **Silent Model Status Pill:** Clean display of active AI provider (e.g., `Model: Groq Free`, `Model: Local Ollama`).
  - **Right Collapsible Pane:** Live interactive preview frame (`#previewFrame`), 1-click **Undo Step** (`POST /api/undo` via `kernel_git_time_machine`), and 1-click **Publish / Ship** (`POST /api/mission`).

#### 2. Pro Inspector Mode (Engineers & Deep Debugging, `Ctrl+Shift+I` or Top-Right Toggle)
- **Live 12-Gate Proof-of-Done Scorecard:** Real-time scores and status across all Sentinel quality gates.
- **Z3 Formal Verification Theorem Seals:** Live mathematical verification status for deadlock freedom, financial conservation, and idempotency.
- **76 Native MCP Tool Directory:** Searchable catalog with direct JSON-RPC test execution.
- **Real-Time SSE Event Stream:** Raw event inspection from `/api/ag-ui/stream` (`RUN_STARTED`, `TOOL_CALL_START`, `STATE_DELTA`, `Z3_PROOF_VERIFIED`, `GATE_SCORECARD`, `RUN_FINISHED`).
- **Subsystems Inspector:** Bifrost router 4-tier waterfall, 22 subagent genomes, 11 peer engines (including Hermes), active Git worktrees, and live RSS memory/SQLite WAL metrics.

### 7.2 Guided 4-Step First-Run Onboarding Wizard (`/api/onboarding/*`)

First-time users are greeted by an automated 4-step wizard modal (`#wizardModal`), re-openable anytime from Settings:
- **Step 1 — Language & Theme:** Select `English` or `العربية (مصري)` and Light/Dark mode. Dynamically loads strict bundles from `src/praxis_command/locales/` (`en.json` or `ar-EG.json`).
- **Step 2 — Detect & Connect Tools:** Queries `GET /api/onboarding/scan-tools` to discover installed developer tools across the host: Zed, Antigravity, OpenHands, Hermes Agent, Claude Code, Codex, Opencode, Aider, Ollama, GitHub CLI (`gh`), and Tailscale.
- **Step 3 — Accounts & AI Models:** Queries `GET /api/onboarding/check-accounts` to verify GitHub authentication and reachable AI providers. Allows 1-click connection testing via `POST /api/onboarding/test-model`.
- **Step 4 — Phone Pairing & Launch:** Generates instant pairing credentials and runs a silent health check via `POST /api/onboarding/complete` before launching Focus Mode.

### 7.3 Zero-Friction 15-Second Phone Pairing & Mobile PWA (`/mobile`)

Connects smartphones to the local PraXis workstation in seconds without manual TLS certificate installations:
- **Instant Pairing Credentials:** `POST /api/pair/create` generates a random 6-digit PIN and signed session token (5-minute TTL).
- **Dual URL Resolution:** Automatically detects the local LAN IP (`http://<ip>:8420/mobile?pin=<PIN>`) and encrypted Tailscale HTTPS URL (`https://<host>.ts.net:8443/mobile?pin=<PIN>`).
- **Inline SVG QR Code:** Renders a clean, zero-dependency vector QR code directly in JSON for camera scanning.
- **Mobile Focus PWA (`/mobile`):** Dedicated mobile-optimized interface with task status, plain-language stepper, quick prompt input, and 1-tap Approve/Undo/Stop controls.
- **Android APK (`praxis-command.apk`):** Native WebView wrapper with background `ntfy` push notification support.

### 7.4 Tauri v2 Native Desktop Shell & Hyprland Integration

PraXis OS runs as a first-class native desktop application (`src/praxis_command/desktop/`):
- **Scaffold:** Tauri v2 application configured in `src-tauri/tauri.conf.json`, `Cargo.toml`, and `src/main.rs` targeting `http://127.0.0.1:8420`.
- **Sidecar Lifecycle:** Automatically inspects and starts `praxis-command.service` and `praxis-aegis.service` on application launch.
- **Wayland / Hyprland Safety:** `config/praxis-desktop-launch.sh` sets `WEBKIT_DISABLE_DMABUF_RENDERER=1` to prevent GPU buffer flickering on Wayland/Hyprland hybrid graphics setups.
- **Desktop Launcher:** Installed at `~/.local/share/applications/praxis-desktop.desktop` and invocable via CLI command `praxis desktop`.

### 7.5 Linux Desktop Operations (CachyOS + Hyprland)
- **Daemon Management:**
  ```fish
  systemctl --user start praxis-command.service
  systemctl --user start praxis-aegis.service
  systemctl --user status praxis-command
  ```
- **Port Bindings:**
  - HTTP Control Plane: `http://127.0.0.1:8420`
  - HTTPS Zero-Trust Dashboard: `https://127.0.0.1:8443`
  - Chrome DevTools Protocol: `http://127.0.0.1:9222`
- **Hyprland IPC & Keybindings:**
  Add to `~/.config/hypr/hyprland.conf`:
  ```ini
  bind = SUPER, P, exec, praxis desktop
  bind = SUPER SHIFT, P, exec, praxis gates
  ```

### 7.6 Android Mobile Operations (`praxis-command.apk`)
- **Installation:**
  Download `praxis-command.apk` from GitHub Releases (`~/.cache/praxis/apk/praxis-command.apk`) and install via ADB:
  ```bash
  adb install -r ~/.cache/praxis/apk/praxis-command.apk
  ```
- **Tailscale & Remote Zero-Trust Mesh:**
  Access the dashboard remotely over encrypted Tailscale VPN at `https://omrshrifmo-pc.tail811f30.ts.net:8443`.
- **Real-Time Push Notifications:**
  Integrated `ntfy` topic: `https://ntfy.sh/praxis_omrshrifmo_events` for real-time mission status cards.
- **Termux CLI Operations:**
  ```bash
  curl -sf -N http://127.0.0.1:8420/api/ag-ui/stream
  praxis status
  praxis build --preset orderix
  ```

---
*PraXis OS Handbook — Living software verified under mathematical proof. Zero mocks, zero clamps.*
