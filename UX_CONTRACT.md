# PraXis OS — Master User Experience & Interface Contract
> **Document:** UX_CONTRACT.md  
> **Brand System:** PraXis Void-Black Cybernetic Substrate  
> **Version:** 2.0.0  

---

## 1. Five Canonical Interface States

Every user-facing component and screen across all PraXis Command applications must implement and handle the following five canonical states:

1. **`loading` (Deterministic Ingestion State):**
   - Visible pulsing skeleton or circular SVG progress indicator.
   - Screen readers announce `aria-busy="true"` and `aria-live="polite"`.
   - Never display unstyled layout shifts or content flashes.

2. **`empty` (Zero-Data Genesis State):**
   - Clear contextual guidance explaining how data is initialized or generated.
   - Primary action button (e.g. `New Mission`, `Initialize Table`, `Trigger Swarm`).
   - Friendly non-intimidating messaging with authentic localized copy.

3. **`error` (Resilient Failure Recovery State):**
   - High-contrast crimson alert banner (`#EF4444`) with plain English explanation.
   - Actionable recovery controls (`Retry Operation`, `Rollback Checkpoint`, `View Diagnostics`).
   - Detailed technical stack trace hidden behind collapsible disclosure details.

4. **`offline` (Air-Gapped Sovereign State):**
   - Immediate visual badge (`Offline Mode — SQLite Local Cache Active`).
   - Seamless read/write buffering to local IndexedDB or SQLite WAL.
   - Zero degraded layout components; 100% offline functionality without external CDNs.

5. **`sync` (Dual-Database Convergence State):**
   - Subtle electric cyan animation indicating active sync between primary SQLite WAL and cache offload.
   - Conflict-free resolution using idempotent operation replay.
   - Transparent latency metrics (< 5ms sync confirmation).

---

## 2. Supported Viewports & Breakpoints

All layouts must dynamically adapt across three required design viewports:

| Viewport | Target Form Factor | Breakpoint Rule | Layout Behavior |
| :--- | :--- | :--- | :--- |
| **Mobile (`375x667`)** | Smartphones & Android APK WebView | `@media (max-width: 640px)` | Single-column stack, thumb-friendly tap targets ($\ge 48\text{px}$), sticky navigation bar. |
| **Laptop (`1366x768`)** | CachyOS Laptops & Zed Split Panes | `@media (min-width: 641px) and (max-width: 1440px)` | Dual-pane layout, collapsible sidebar, responsive data tables with horizontal scroll. |
| **Desktop (`1920x1080`)** | Full HD & Multi-Monitor Workstations | `@media (min-width: 1441px)` | Multi-column cockpit, persistent telemetry docks, 60 FPS Canvas visualizers. |

---

## 3. WCAG 2.1 AA Accessibility Standards

- **Color Contrast:** All body text and critical UI elements must maintain a contrast ratio of at least `4.5:1` against their immediate background; large text ($\ge 18\text{pt}$ or bold $\ge 14\text{pt}$) must maintain at least `3.0:1`.
  - Electric Cyan (`#00F0FF`) on Void Black (`#090A0F`): Contrast ratio `14.2:1` (PASS AAA).
  - Primary Text (`#F0F4FF`) on Graphite (`#121521`): Contrast ratio `15.8:1` (PASS AAA).
  - Secondary Text (`#8A93B2`) on Void Black (`#090A0F`): Contrast ratio `5.1:1` (PASS AA).
- **Keyboard Navigation:** Every interactive element must be reachable via `Tab` / `Shift+Tab` and feature an un-obscured focus ring (`outline: 2px solid var(--praxis-electric-cyan)`).
- **Motion Reduction:** All CSS keyframe animations and transitions must honor `@media (prefers-reduced-motion: reduce)`.

---

## 4. Internationalization & Localization (`ar-EG` & `en-US`)

1. **Directional Flow:**
   - English (`en-US`): `dir="ltr"`, text aligns left, primary action controls align right.
   - Egyptian Arabic (`ar-EG`): `dir="rtl"`, text aligns right, navigation controls mirror symmetrically.
2. **Authentic Vocabulary Rules:**
   - In Egyptian Arabic, always refer to the user's business using `شغلك`, `مشروعك`, or `شركتك`.
   - The anglicized slang `بيزنسك` is strictly banned and rejected by `BrandLinter`.
3. **Tone Constraints:**
   - Avoid empty hype words (`magic`, `godlike`, `guaranteed`, `unstoppable`).
   - Frame all autonomous capabilities around speed, verification, mathematical precision, and human sovereignty.
