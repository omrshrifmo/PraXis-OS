# PraXis OS Security Policy & Vulnerability Disclosure
> **SPDX-License-Identifier:** Apache-2.0  

---

## Supported Versions
| Version | Supported |
| :--- | :--- |
| `1.2.x` | Yes |
| `1.1.x` | Upgrades recommended |
| `< 1.1.0` | No |

## Security Guarantees
1. **Zero Plaintext Secrets:** Pre-commit and Sentinel Gate 8 enforce automated gitleaks secret scanning across every source file.
2. **Deterministic Sandboxing:** All untrusted executions occur within bounded subprocesses constrained by 64 MB systemd cgroups.
3. **Formal Invariant Verification:** Z3 SMT prover certifies freedom from deadlock cycles and offline sync idempotency before code release.
4. **Supply Chain Hygiene:** Strict pinning of dependencies and cryptographic hashing of all evidence store records.

## Reporting a Vulnerability
Report security concerns directly to the project maintainers via `https://github.com/omrshrifmo/PraXis-OS/security/advisories`.
