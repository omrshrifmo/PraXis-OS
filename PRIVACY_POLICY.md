# PraXis OS Privacy Policy & Data Sovereignty Charter
> **Effective Date:** November 17, 2026  
> **Compliance Standards:** EU General Data Protection Regulation (GDPR) & Egyptian Personal Data Protection Law (PDPL No. 151 of 2020)  
> **SPDX-License-Identifier:** Apache-2.0  

---

## 1. Zero-Cloud Local Sovereignty Guarantee
PraXis OS is architected as an autonomous, local-first operating system. All operational telemetry, reasoning traces, vector indexes, knowledge base entries, and financial records reside exclusively in your local SQLite WAL databases (`~/.gemini/config/memory/praxis_os.db` and `/cache/praxis/praxis_os.db`). PraXis OS transmits zero private codebase data or personal identifier information to external clouds unless explicitly configured by the sovereign operator.

## 2. Egyptian Personal Data Protection Law (PDPL Law 151/2020) Alignment
In adherence to Law No. 151 of 2020:
- **Data Minimization:** No unnecessary personal data is processed or collected.
- **Cross-Border Transfer:** No data is transferred across borders without explicit sovereign operator initiation.
- **Data Subject Rights:** Operators maintain complete access, rectification, erasure, and portability controls via native SQLite WAL tools (`praxis db`).

## 3. GDPR Compliance Invariants
- **Right to Erasure (Article 17):** Single-command purge via `kernel_evolve` or `praxis db` resets.
- **Privacy by Design (Article 25):** 64 MB memory cgroups, local-first mathematical solvers (Tier 0 Z3/OR-Tools), and local encrypted storage.
- **Data Portability (Article 20):** Full export of all knowledge graphs and memories in open JSON and SQLite formats via `kernel_skill_pack_exporter`.

## 4. Substrate Isolation
- Systemd cgroups limit RAM consumption to 64 MB per daemon.
- Local Unix sockets and loopback listeners (`127.0.0.1:8420`, `127.0.0.1:8443`) reject unauthorized external WAN network interfaces unless tunneled via sovereign Tailscale mesh.
