"""Multi-Company, Sister-Company, Brand & Team Portfolio Engine (PraXis OS v5.2.0)."""

from __future__ import annotations

import json
import re
import time
import uuid
from typing import Any

from praxis_os.db import PraxisDB

DEFAULT_LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="4"/>'
    '<path d="M8 15V9h4a2 2 0 0 1 0 4H8"/></svg>'
)


def _slugify(text: str) -> str:
    clean = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return (clean or f"item-{uuid.uuid4().hex[:6]}")[:64]


def sanitize_inline_svg(svg_text: str) -> str:
    """Ensure logo_svg is a safe inline <svg> with zero <script>, event handlers, <img>, or external URLs."""
    raw = (svg_text or "").strip()
    if not raw:
        return DEFAULT_LOGO_SVG
    if "<svg" not in raw.lower():
        return DEFAULT_LOGO_SVG
    cleaned = re.sub(r"<script\b[^>]*>.*?</script>", "", raw, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<img\b[^>]*>", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\son[a-z]+\s*=\s*(['\"]).*?\1", "", cleaned, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"https?://[^\s'\"]+", "", cleaned, flags=re.IGNORECASE)
    return cleaned


def ensure_solo_owner(db: PraxisDB) -> dict[str, Any]:
    """Auto-seed local Solo Founder owner profile with zero login wall."""
    row = db.conn.execute("SELECT * FROM workspace_members WHERE id = 'owner_local'").fetchone()
    if row:
        return dict(row)
    now = time.time()
    db.conn.execute(
        """INSERT OR IGNORE INTO workspace_members
           (id, display_name, handle, email, github_username, role, scope_type, scope_id, status, created_at, updated_at)
           VALUES ('owner_local', 'Solo Founder', 'founder', '', '', 'owner', 'global', '', 'active', ?, ?)""",
        (now, now),
    )
    db.conn.commit()
    return dict(db.conn.execute("SELECT * FROM workspace_members WHERE id = 'owner_local'").fetchone())


def get_team_config(db: PraxisDB) -> dict[str, Any]:
    ensure_solo_owner(db)
    mode = db.get_setting("team_mode", "solo")
    policy = db.get_setting("approval_policy", "solo_instant")
    return {"mode": mode, "approval_policy": policy}


def set_team_config(mode: str, approval_policy: str, db: PraxisDB, actor_id: str = "owner_local") -> dict[str, Any]:
    norm_mode = "team" if mode == "team" else "solo"
    norm_policy = "require_lead_approval" if approval_policy == "require_lead_approval" else "solo_instant"
    db.set_setting("team_mode", norm_mode)
    db.set_setting("approval_policy", norm_policy)
    record_audit(
        db,
        actor_id=actor_id,
        action="update_team_config",
        entity_type="team_config",
        entity_id="workspace",
        summary=f"Set workspace mode={norm_mode}, approval_policy={norm_policy}",
    )
    return {"ok": True, "mode": norm_mode, "approval_policy": norm_policy}


def record_audit(
    db: PraxisDB,
    actor_id: str,
    action: str,
    entity_type: str,
    entity_id: str,
    org_id: str = "",
    brand_id: str = "",
    summary: str = "",
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    member = db.conn.execute("SELECT display_name FROM workspace_members WHERE id = ?", (actor_id,)).fetchone()
    actor_name = str(member["display_name"]) if member else actor_id
    aid = f"aud_{int(time.time() * 1000)}_{uuid.uuid4().hex[:6]}"
    now = time.time()
    db.conn.execute(
        """INSERT INTO portfolio_audit_log
           (id, actor_id, actor_name, action, entity_type, entity_id, org_id, brand_id, summary, details_json, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (aid, actor_id, actor_name, action, entity_type, entity_id, org_id, brand_id, summary, json.dumps(details or {}), now),
    )
    db.conn.commit()
    return {"id": aid, "actor_id": actor_id, "actor_name": actor_name, "action": action, "summary": summary, "created_at": now}


def list_audit_log(db: PraxisDB, limit: int = 50, org_id: str = "") -> list[dict[str, Any]]:
    if org_id:
        rows = db.conn.execute(
            "SELECT * FROM portfolio_audit_log WHERE org_id = ? ORDER BY created_at DESC LIMIT ?",
            (org_id, int(limit)),
        ).fetchall()
    else:
        rows = db.conn.execute(
            "SELECT * FROM portfolio_audit_log ORDER BY created_at DESC LIMIT ?", (int(limit),)
        ).fetchall()
    return [dict(r) for r in rows]


# --- Organizations & Relationships ---


def list_orgs(db: PraxisDB) -> list[dict[str, Any]]:
    rows = db.conn.execute("SELECT * FROM organizations ORDER BY created_at ASC").fetchall()
    out: list[dict[str, Any]] = []
    for r in rows:
        d = dict(r)
        try:
            d["metadata"] = json.loads(d.get("metadata_json") or "{}")
        except Exception:
            d["metadata"] = {}
        out.append(d)
    return out


def get_org(db: PraxisDB, org_id: str) -> dict[str, Any] | None:
    row = db.conn.execute("SELECT * FROM organizations WHERE id = ? OR slug = ?", (org_id, org_id)).fetchone()
    if not row:
        return None
    d = dict(row)
    try:
        d["metadata"] = json.loads(d.get("metadata_json") or "{}")
    except Exception:
        d["metadata"] = {}
    return d


def upsert_org(db: PraxisDB, payload: dict[str, Any], org_id: str | None = None, actor_id: str = "owner_local") -> dict[str, Any]:
    now = time.time()
    oid = org_id or str(payload.get("id") or f"org_{uuid.uuid4().hex[:8]}")
    existing = get_org(db, oid) or {}
    name = str(payload.get("name") or existing.get("name") or "New Company").strip()
    slug = str(payload.get("slug") or existing.get("slug") or _slugify(name))
    # Ensure slug uniqueness on create
    if not existing:
        dup = db.conn.execute("SELECT id FROM organizations WHERE slug = ?", (slug,)).fetchone()
        if dup:
            slug = f"{slug}-{oid[-4:]}"

    org_type = str(payload.get("org_type") or existing.get("org_type") or "mother")
    parent_org_id = payload.get("parent_org_id", existing.get("parent_org_id")) or None
    meta = json.dumps(payload.get("metadata") if isinstance(payload.get("metadata"), dict) else existing.get("metadata", {}))

    db.conn.execute(
        """INSERT INTO organizations
           (id, parent_org_id, org_type, slug, name, description, legal_entity, domain,
            github_org, hf_org, billing_currency, status, metadata_json, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(id) DO UPDATE SET
             parent_org_id = excluded.parent_org_id,
             org_type = excluded.org_type,
             name = excluded.name,
             description = excluded.description,
             legal_entity = excluded.legal_entity,
             domain = excluded.domain,
             github_org = excluded.github_org,
             hf_org = excluded.hf_org,
             billing_currency = excluded.billing_currency,
             status = excluded.status,
             metadata_json = excluded.metadata_json,
             updated_at = excluded.updated_at""",
        (
            oid,
            parent_org_id,
            org_type,
            slug,
            name,
            str(payload.get("description") if "description" in payload else existing.get("description", "")),
            str(payload.get("legal_entity") if "legal_entity" in payload else existing.get("legal_entity", "")),
            str(payload.get("domain") if "domain" in payload else existing.get("domain", "")),
            str(payload.get("github_org") if "github_org" in payload else existing.get("github_org", "")),
            str(payload.get("hf_org") if "hf_org" in payload else existing.get("hf_org", "")),
            str(payload.get("billing_currency") if "billing_currency" in payload else existing.get("billing_currency", "USD")),
            str(payload.get("status") or existing.get("status") or "active"),
            meta,
            float(existing.get("created_at") or now),
            now,
        ),
    )
    db.conn.commit()
    record_audit(
        db,
        actor_id=actor_id,
        action="update_org" if existing else "create_org",
        entity_type="organization",
        entity_id=oid,
        org_id=oid,
        summary=f"{'Updated' if existing else 'Created'} {org_type} company '{name}'",
    )
    return get_org(db, oid) or {"id": oid, "name": name}


def delete_org(db: PraxisDB, org_id: str, actor_id: str = "owner_local") -> bool:
    db.conn.execute("DELETE FROM org_relationships WHERE source_org_id = ? OR target_org_id = ?", (org_id, org_id))
    cur = db.conn.execute("DELETE FROM organizations WHERE id = ?", (org_id,))
    db.conn.commit()
    if cur.rowcount > 0:
        record_audit(db, actor_id=actor_id, action="delete_org", entity_type="organization", entity_id=org_id, summary=f"Deleted organization {org_id}")
        return True
    return False


def list_org_relationships(db: PraxisDB) -> list[dict[str, Any]]:
    rows = db.conn.execute("SELECT * FROM org_relationships ORDER BY created_at DESC").fetchall()
    return [dict(r) for r in rows]


def create_org_relationship(
    db: PraxisDB,
    source_org_id: str,
    target_org_id: str,
    relation_type: str = "sister_of",
    notes: str = "",
    actor_id: str = "owner_local",
) -> dict[str, Any]:
    rid = f"rel_{uuid.uuid4().hex[:8]}"
    now = time.time()
    db.conn.execute(
        "INSERT INTO org_relationships (id, source_org_id, target_org_id, relation_type, notes, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (rid, source_org_id, target_org_id, relation_type, notes, now),
    )
    db.conn.commit()
    record_audit(
        db,
        actor_id=actor_id,
        action="link_orgs",
        entity_type="org_relationship",
        entity_id=rid,
        org_id=source_org_id,
        summary=f"Linked {source_org_id} -[{relation_type}]-> {target_org_id}",
    )
    return {"id": rid, "source_org_id": source_org_id, "target_org_id": target_org_id, "relation_type": relation_type, "notes": notes, "created_at": now}


def delete_org_relationship(db: PraxisDB, rel_id: str) -> bool:
    cur = db.conn.execute("DELETE FROM org_relationships WHERE id = ?", (rel_id,))
    db.conn.commit()
    return cur.rowcount > 0


# --- Brands ---


def _hydrate_brand(row: Any) -> dict[str, Any]:
    d = dict(row)
    for src, dst in (("typography_json", "typography"), ("voice_tone_json", "voice_tone")):
        try:
            d[dst] = json.loads(d.get(src) or "{}")
        except Exception:
            d[dst] = {}
    return d


def list_brands(db: PraxisDB, org_id: str = "") -> list[dict[str, Any]]:
    if org_id:
        rows = db.conn.execute("SELECT * FROM brands WHERE org_id = ? ORDER BY created_at ASC", (org_id,)).fetchall()
    else:
        rows = db.conn.execute("SELECT * FROM brands ORDER BY created_at ASC").fetchall()
    return [_hydrate_brand(r) for r in rows]


def get_brand(db: PraxisDB, brand_id: str) -> dict[str, Any] | None:
    row = db.conn.execute("SELECT * FROM brands WHERE id = ? OR slug = ?", (brand_id, brand_id)).fetchone()
    return _hydrate_brand(row) if row else None


def upsert_brand(db: PraxisDB, payload: dict[str, Any], brand_id: str | None = None, actor_id: str = "owner_local") -> dict[str, Any]:
    now = time.time()
    bid = brand_id or str(payload.get("id") or f"brand_{uuid.uuid4().hex[:8]}")
    existing = get_brand(db, bid) or {}
    name = str(payload.get("name") or existing.get("name") or "New Brand").strip()
    slug = str(payload.get("slug") or existing.get("slug") or _slugify(name))
    if not existing:
        dup = db.conn.execute("SELECT id FROM brands WHERE slug = ?", (slug,)).fetchone()
        if dup:
            slug = f"{slug}-{bid[-4:]}"

    org_id = str(payload.get("org_id") or existing.get("org_id") or "")
    logo_svg = sanitize_inline_svg(str(payload.get("logo_svg") if "logo_svg" in payload else existing.get("logo_svg", "")))
    typo = json.dumps(payload.get("typography") if isinstance(payload.get("typography"), dict) else existing.get("typography", {"display": "Space Grotesk", "mono": "JetBrains Mono"}))
    voice = json.dumps(payload.get("voice_tone") if isinstance(payload.get("voice_tone"), dict) else existing.get("voice_tone", {"tone": "clear, human, deterministic", "banned_terms": []}))

    db.conn.execute(
        """INSERT INTO brands
           (id, org_id, slug, name, tagline, logo_svg, primary_color, accent_color,
            typography_json, voice_tone_json, website_url, status, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(id) DO UPDATE SET
             org_id = excluded.org_id,
             name = excluded.name,
             tagline = excluded.tagline,
             logo_svg = excluded.logo_svg,
             primary_color = excluded.primary_color,
             accent_color = excluded.accent_color,
             typography_json = excluded.typography_json,
             voice_tone_json = excluded.voice_tone_json,
             website_url = excluded.website_url,
             status = excluded.status,
             updated_at = excluded.updated_at""",
        (
            bid,
            org_id,
            slug,
            name,
            str(payload.get("tagline") if "tagline" in payload else existing.get("tagline", "")),
            logo_svg,
            str(payload.get("primary_color") or existing.get("primary_color") or "#00F0FF"),
            str(payload.get("accent_color") or existing.get("accent_color") or "#3BA1E3"),
            typo,
            voice,
            str(payload.get("website_url") if "website_url" in payload else existing.get("website_url", "")),
            str(payload.get("status") or existing.get("status") or "active"),
            float(existing.get("created_at") or now),
            now,
        ),
    )
    db.conn.commit()
    record_audit(
        db,
        actor_id=actor_id,
        action="update_brand" if existing else "create_brand",
        entity_type="brand",
        entity_id=bid,
        org_id=org_id,
        brand_id=bid,
        summary=f"{'Updated' if existing else 'Created'} brand '{name}'",
    )
    return get_brand(db, bid) or {"id": bid, "name": name}


def delete_brand(db: PraxisDB, brand_id: str, actor_id: str = "owner_local") -> bool:
    cur = db.conn.execute("DELETE FROM brands WHERE id = ?", (brand_id,))
    db.conn.commit()
    if cur.rowcount > 0:
        record_audit(db, actor_id=actor_id, action="delete_brand", entity_type="brand", entity_id=brand_id, brand_id=brand_id, summary=f"Deleted brand {brand_id}")
        return True
    return False


def get_brand_tokens(db: PraxisDB, brand_id: str) -> dict[str, Any] | None:
    b = get_brand(db, brand_id)
    if not b:
        return None
    org = get_org(db, b["org_id"]) if b.get("org_id") else None
    typo = b.get("typography") or {}
    css = (
        f":root {{\n"
        f"  --brand-primary: {b['primary_color']};\n"
        f"  --brand-accent: {b['accent_color']};\n"
        f"  --brand-font-display: {typo.get('display', 'Space Grotesk')};\n"
        f"  --brand-font-mono: {typo.get('mono', 'JetBrains Mono')};\n"
        f"}}"
    )
    return {
        "brand_id": b["id"],
        "name": b["name"],
        "tagline": b["tagline"],
        "primary_color": b["primary_color"],
        "accent_color": b["accent_color"],
        "typography": typo,
        "voice_tone": b.get("voice_tone") or {},
        "logo_svg": b["logo_svg"],
        "css_variables": css,
        "github_org": (org or {}).get("github_org", ""),
        "hf_org": (org or {}).get("hf_org", ""),
    }


# --- Team Members ---


def list_members(db: PraxisDB) -> list[dict[str, Any]]:
    ensure_solo_owner(db)
    rows = db.conn.execute("SELECT * FROM workspace_members ORDER BY created_at ASC").fetchall()
    return [dict(r) for r in rows]


def upsert_member(db: PraxisDB, payload: dict[str, Any], member_id: str | None = None, actor_id: str = "owner_local") -> dict[str, Any]:
    now = time.time()
    mid = member_id or str(payload.get("id") or f"mbr_{uuid.uuid4().hex[:8]}")
    row = db.conn.execute("SELECT * FROM workspace_members WHERE id = ?", (mid,)).fetchone()
    existing = dict(row) if row else {}
    display_name = str(payload.get("display_name") or existing.get("display_name") or "Team Member")
    handle = str(payload.get("handle") or existing.get("handle") or _slugify(display_name))
    role = str(payload.get("role") or existing.get("role") or "engineer")
    db.conn.execute(
        """INSERT INTO workspace_members
           (id, display_name, handle, email, github_username, role, scope_type, scope_id, status, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(id) DO UPDATE SET
             display_name = excluded.display_name,
             handle = excluded.handle,
             email = excluded.email,
             github_username = excluded.github_username,
             role = excluded.role,
             scope_type = excluded.scope_type,
             scope_id = excluded.scope_id,
             status = excluded.status,
             updated_at = excluded.updated_at""",
        (
            mid,
            display_name,
            handle,
            str(payload.get("email") if "email" in payload else existing.get("email", "")),
            str(payload.get("github_username") if "github_username" in payload else existing.get("github_username", "")),
            role,
            str(payload.get("scope_type") or existing.get("scope_type") or "global"),
            str(payload.get("scope_id") if "scope_id" in payload else existing.get("scope_id", "")),
            str(payload.get("status") or existing.get("status") or "active"),
            float(existing.get("created_at") or now),
            now,
        ),
    )
    db.conn.commit()
    record_audit(
        db,
        actor_id=actor_id,
        action="update_member" if existing else "add_member",
        entity_type="member",
        entity_id=mid,
        summary=f"{'Updated' if existing else 'Added'} member '{display_name}' ({role})",
    )
    return dict(db.conn.execute("SELECT * FROM workspace_members WHERE id = ?", (mid,)).fetchone())


def delete_member(db: PraxisDB, member_id: str, actor_id: str = "owner_local") -> bool:
    if member_id == "owner_local":
        return False
    cur = db.conn.execute("DELETE FROM workspace_members WHERE id = ?", (member_id,))
    db.conn.commit()
    if cur.rowcount > 0:
        record_audit(db, actor_id=actor_id, action="remove_member", entity_type="member", entity_id=member_id, summary=f"Removed member {member_id}")
        return True
    return False


# --- Portfolio Rollup Tree ---


def get_portfolio_tree(db: PraxisDB) -> dict[str, Any]:
    orgs = list_orgs(db)
    rels = list_org_relationships(db)
    brands = list_brands(db)
    runs = [dict(r) for r in db.conn.execute("SELECT id, title, status, stage, org_id, brand_id FROM factory_runs").fetchall()]
    team = get_team_config(db)
    members = list_members(db)

    brands_by_org: dict[str, list[dict[str, Any]]] = {}
    for b in brands:
        b_runs = [r for r in runs if r.get("brand_id") == b["id"]]
        b["product_count"] = len(b_runs)
        b["shipped_count"] = sum(1 for r in b_runs if r.get("status") == "shipped")
        b["products"] = b_runs
        brands_by_org.setdefault(b["org_id"], []).append(b)

    children_by_parent: dict[str | None, list[dict[str, Any]]] = {}
    for o in orgs:
        o_runs = [r for r in runs if r.get("org_id") == o["id"]]
        o["brands"] = brands_by_org.get(o["id"], [])
        o["product_count"] = len(o_runs)
        o["active_runs"] = sum(1 for r in o_runs if r.get("status") in ("building", "testing", "awaiting_approval", "awaiting_ship"))
        o["shipped_count"] = sum(1 for r in o_runs if r.get("status") == "shipped")
        o["sisters"] = [
            rel for rel in rels if rel["source_org_id"] == o["id"] or rel["target_org_id"] == o["id"]
        ]
        children_by_parent.setdefault(o.get("parent_org_id"), []).append(o)

    def _attach_children(node: dict[str, Any]) -> dict[str, Any]:
        subs = [_attach_children(c) for c in children_by_parent.get(node["id"], [])]
        node["subsidiaries"] = subs
        node["children"] = subs
        return node

    roots = [_attach_children(r) for r in children_by_parent.get(None, [])]
    unassigned_runs = [r for r in runs if not r.get("org_id")]

    return {
        "tree": roots,
        "organizations": orgs,
        "relationships": rels,
        "brands": brands,
        "unassigned_products": unassigned_runs,
        "team_config": team,
        "member_count": len(members),
        "totals": {
            "organizations": len(orgs),
            "brands": len(brands),
            "relationships": len(rels),
            "products": len(runs),
            "shipped": sum(1 for r in runs if r.get("status") == "shipped"),
        },
    }
