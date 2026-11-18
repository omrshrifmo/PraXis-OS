# Specification: PraXis OS Sovereign Civilization
> **Standard:** Behavior-Driven Contract (Given / When / Then)  
> **Domain Preset:** orderix  
> **Timestamp:** 2026-11-18 16:00:53 UTC  

## 1. Functional Requirements
### FR-001: Core Entity Ingestion
- **Given** valid domain inputs for orderix
- **When** the transaction is executed
- **Then** state shall persist to SQLite WAL without data loss and satisfy all invariant balance equations:
- `subtotal + tax + service == net`
- `capacity >= 1`
- `amount >= 0.0`

### FR-002: User Verification & Localization
- **Given** an operator viewing the application in `ar-EG` or `en-US`
- **When** language direction shifts
- **Then** vocabulary shall strictly follow brand guidelines (`شغلك`, `مشروعك`, `شركتك`) and contrast shall meet WCAG 2.1 AA.
