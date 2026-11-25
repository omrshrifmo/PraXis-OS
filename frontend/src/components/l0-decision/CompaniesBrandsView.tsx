import { useCallback, useEffect, useState } from 'react';
import {
  Building2,
  GitFork,
  Palette,
  Plus,
  Rocket,
  ShieldCheck,
  Trash2,
  Users,
} from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface OrgItem {
  id: string;
  parent_org_id: string | null;
  org_type: string;
  slug: string;
  name: string;
  description: string;
  github_org: string;
  hf_org: string;
  status: string;
  brands?: BrandItem[];
  children?: OrgItem[];
  product_count?: number;
}

interface BrandItem {
  id: string;
  org_id: string;
  slug: string;
  name: string;
  tagline: string;
  logo_svg: string;
  primary_color: string;
  accent_color: string;
  typography_json?: string;
  voice_tone_json?: string;
  website_url?: string;
}

interface OrgRelationship {
  id: string;
  source_org_id: string;
  target_org_id: string;
  relation_type: string;
  notes: string;
}

interface TeamMember {
  id: string;
  display_name: string;
  email: string;
  role: string;
  status: string;
}

interface AuditEntry {
  id: string;
  actor_id: string;
  action: string;
  target_type: string;
  target_id: string;
  created_at: string;
}

interface PortfolioTreeResponse {
  tree: OrgItem[];
  organizations: OrgItem[];
  relationships: OrgRelationship[];
  brands: BrandItem[];
  unassigned_products: { id: string; title: string; status: string }[];
  team_config: { mode: string; approval_policy: string };
  member_count: number;
  totals: {
    organizations: number;
    brands: number;
    relationships: number;
    products: number;
  };
}

type TabId = 'tree' | 'brands' | 'team';

export function CompaniesBrandsView() {
  const { locale, setRoute, setPortfolioContext } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);

  const [tab, setTab] = useState<TabId>('tree');
  const [treeData, setTreeData] = useState<PortfolioTreeResponse | null>(null);
  const [members, setMembers] = useState<TeamMember[]>([]);
  const [auditLog, setAuditLog] = useState<AuditEntry[]>([]);

  // Create company form
  const [showOrgForm, setShowOrgForm] = useState(false);
  const [orgName, setOrgName] = useState('');
  const [orgType, setOrgType] = useState('mother');
  const [parentOrgId, setParentOrgId] = useState('');
  const [orgDesc, setOrgDesc] = useState('');
  const [orgGithub, setOrgGithub] = useState('');
  const [orgHf, setOrgHf] = useState('');

  // Sister link form
  const [sisterSource, setSisterSource] = useState('');
  const [sisterTarget, setSisterTarget] = useState('');
  const [relType, setRelType] = useState('sister_of');

  // Brand studio form
  const [brandOrgId, setBrandOrgId] = useState('');
  const [brandName, setBrandName] = useState('');
  const [brandTagline, setBrandTagline] = useState('');
  const [brandPrimary, setBrandPrimary] = useState('#3BA1E3');
  const [brandAccent, setBrandAccent] = useState('#8B5CF6');
  const [brandFontDisplay, setBrandFontDisplay] = useState('Space Grotesk');
  const [brandFontMono, setBrandFontMono] = useState('JetBrains Mono');
  const [brandWebsite, setBrandWebsite] = useState('');
  const [brandBanned, setBrandBanned] = useState('');
  const [brandLogoSvg, setBrandLogoSvg] = useState(
    '<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><rect width="32" height="32" rx="8" fill="#3BA1E3"/><circle cx="16" cy="16" r="7" fill="#FFFFFF"/></svg>',
  );

  // Team member form
  const [memberName, setMemberName] = useState('');
  const [memberEmail, setMemberEmail] = useState('');
  const [memberRole, setMemberRole] = useState('engineer');
  const [memberScopeType, setMemberScopeType] = useState('global');

  const loadPortfolio = useCallback(async () => {
    try {
      const [tResp, mResp, aResp] = await Promise.all([
        fetch('/api/v4/portfolio/tree'),
        fetch('/api/v4/team/members'),
        fetch('/api/v4/team/audit?limit=25'),
      ]);
      if (tResp.ok) {
        const d = (await tResp.json()) as PortfolioTreeResponse;
        setTreeData(d);
        if (!brandOrgId && d.organizations?.length) setBrandOrgId(d.organizations[0].id);
        if (!sisterSource && d.organizations?.length) setSisterSource(d.organizations[0].id);
        if (!sisterTarget && d.organizations?.length > 1) setSisterTarget(d.organizations[1].id);
      }
      if (mResp.ok) {
        const md = (await mResp.json()) as { members?: TeamMember[] };
        setMembers(md.members ?? []);
      }
      if (aResp.ok) {
        const ad = (await aResp.json()) as { audit_log?: AuditEntry[] };
        setAuditLog(ad.audit_log ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }, [brandOrgId, sisterSource, sisterTarget]);

  useEffect(() => {
    void loadPortfolio();
  }, [loadPortfolio]);

  async function createOrg(e: React.FormEvent) {
    e.preventDefault();
    if (!orgName.trim()) return;
    await fetch('/api/v4/orgs', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: orgName.trim(),
        org_type: orgType,
        parent_org_id: parentOrgId || null,
        description: orgDesc.trim(),
        github_org: orgGithub.trim(),
        hf_org: orgHf.trim(),
      }),
    });
    setOrgName('');
    setOrgDesc('');
    setParentOrgId('');
    setShowOrgForm(false);
    await loadPortfolio();
  }

  async function deleteOrg(id: string) {
    await fetch(`/api/v4/orgs/${encodeURIComponent(id)}`, { method: 'DELETE' });
    await loadPortfolio();
  }

  async function linkCompanies(e: React.FormEvent) {
    e.preventDefault();
    if (!sisterSource || !sisterTarget || sisterSource === sisterTarget) return;
    await fetch('/api/v4/orgs/relationships', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        source_org_id: sisterSource,
        target_org_id: sisterTarget,
        relation_type: relType,
      }),
    });
    await loadPortfolio();
  }

  async function createBrand(e: React.FormEvent) {
    e.preventDefault();
    if (!brandName.trim() || !brandOrgId) return;
    const bannedTerms = brandBanned
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    await fetch('/api/v4/brands', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        org_id: brandOrgId,
        name: brandName.trim(),
        tagline: brandTagline.trim(),
        primary_color: brandPrimary,
        accent_color: brandAccent,
        typography: { display: brandFontDisplay.trim() || 'Space Grotesk', mono: brandFontMono.trim() || 'JetBrains Mono' },
        website_url: brandWebsite.trim(),
        logo_svg: brandLogoSvg,
        voice_tone: { banned_terms: bannedTerms },
      }),
    });
    setBrandName('');
    setBrandTagline('');
    setBrandWebsite('');
    setBrandBanned('');
    await loadPortfolio();
  }

  async function toggleTeamMode(mode: string, approvalPolicy: string) {
    await fetch('/api/v4/team/config', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mode, approval_policy: approvalPolicy }),
    });
    await loadPortfolio();
  }

  async function addMember(e: React.FormEvent) {
    e.preventDefault();
    if (!memberName.trim()) return;
    await fetch('/api/v4/team/members', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        display_name: memberName.trim(),
        email: memberEmail.trim(),
        role: memberRole,
        scope_type: memberScopeType,
      }),
    });
    setMemberName('');
    setMemberEmail('');
    await loadPortfolio();
  }

  async function deleteMember(id: string) {
    await fetch(`/api/v4/team/members/${encodeURIComponent(id)}`, { method: 'DELETE' });
    await loadPortfolio();
  }

  function renderOrgNode(node: OrgItem, depth = 0) {
    return (
      <div key={node.id} className="flex flex-col gap-2" style={{ marginInlineStart: `${depth * 16}px` }}>
        <div className="p-3 rounded-lg bg-surface-2 border border-border-subtle flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5 min-w-0">
            <Building2 size={16} className="text-primary shrink-0" />
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <span className="font-medium text-sm text-ink-primary truncate">{node.name}</span>
                <span
                  dir="ltr"
                  className="font-mono text-[10px] uppercase px-1.5 py-0.5 rounded bg-primary-soft text-primary"
                >
                  {node.org_type}
                </span>
                <span dir="ltr" className="font-mono text-[10px] text-ink-muted tabular-nums">
                  {node.product_count ?? 0} products
                </span>
              </div>
              {node.description && <p className="text-xs text-ink-secondary truncate">{node.description}</p>}
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              onClick={() => {
                setParentOrgId(node.id);
                setOrgType('subsidiary');
                setShowOrgForm(true);
              }}
              className="px-2 py-1 rounded bg-surface-3 hover:bg-surface-1 text-[11px] text-ink-primary"
            >
              + {t('companies_add_sub_btn')}
            </button>
            <button
              type="button"
              onClick={() => {
                setBrandOrgId(node.id);
                setTab('brands');
              }}
              className="px-2 py-1 rounded bg-surface-3 hover:bg-surface-1 text-[11px] text-ink-primary"
            >
              + {t('brands_new_btn')}
            </button>
            <button
              type="button"
              onClick={() => {
                setPortfolioContext(node.id, node.brands?.[0]?.id ?? null);
                setRoute('my-products');
              }}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-primary text-on-primary text-[11px] font-medium"
            >
              <Rocket size={11} />
              <span>{t('products_new_btn')}</span>
            </button>
            <button
              type="button"
              aria-label={`Delete ${node.name}`}
              onClick={() => void deleteOrg(node.id)}
              className="p-1 text-ink-muted hover:text-danger"
            >
              <Trash2 size={13} />
            </button>
          </div>
        </div>

        {(node.brands ?? []).length > 0 && (
          <div className="flex flex-wrap gap-2 ps-4">
            {(node.brands ?? []).map((b) => (
              <button
                key={b.id}
                type="button"
                onClick={() => {
                  setPortfolioContext(node.id, b.id);
                  setRoute('my-products');
                }}
                className="inline-flex items-center gap-2 px-2.5 py-1 rounded bg-surface-1 border border-border-subtle hover:border-primary text-xs"
              >
                <span
                  className="w-2.5 h-2.5 rounded-full shrink-0"
                  style={{ backgroundColor: b.primary_color }}
                />
                <span className="font-medium text-ink-primary">{b.name}</span>
                {b.tagline && <span className="text-[11px] text-ink-muted">{b.tagline}</span>}
              </button>
            ))}
          </div>
        )}

        {(node.children ?? []).map((child) => renderOrgNode(child, depth + 1))}
      </div>
    );
  }

  const orgs = treeData?.organizations ?? [];
  const brands = treeData?.brands ?? [];
  const relationships = treeData?.relationships ?? [];
  const teamMode = treeData?.team_config?.mode ?? 'solo';
  const approvalPolicy = treeData?.team_config?.approval_policy ?? 'solo_instant';

  return (
    <div className="flex flex-col gap-5 max-w-6xl mx-auto">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display-header text-2xl text-ink-primary">{t('companies_heading')}</h1>
          <p className="text-xs text-ink-secondary mt-1">{t('companies_subtitle')}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => {
              setParentOrgId('');
              setOrgType('holding');
              setShowOrgForm((v) => !v);
            }}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
          >
            <Plus size={14} />
            <span>{t('companies_new_btn')}</span>
          </button>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3" dir="ltr">
        <div className="p-3 rounded-lg bg-surface-2 border border-border-subtle">
          <div className="text-[11px] font-mono text-ink-muted uppercase">Companies</div>
          <div className="text-xl font-mono text-ink-primary tabular-nums">{treeData?.totals?.organizations ?? 0}</div>
        </div>
        <div className="p-3 rounded-lg bg-surface-2 border border-border-subtle">
          <div className="text-[11px] font-mono text-ink-muted uppercase">Brands</div>
          <div className="text-xl font-mono text-ink-primary tabular-nums">{treeData?.totals?.brands ?? 0}</div>
        </div>
        <div className="p-3 rounded-lg bg-surface-2 border border-border-subtle">
          <div className="text-[11px] font-mono text-ink-muted uppercase">Sister Links</div>
          <div className="text-xl font-mono text-ink-primary tabular-nums">{treeData?.totals?.relationships ?? 0}</div>
        </div>
        <div className="p-3 rounded-lg bg-surface-2 border border-border-subtle">
          <div className="text-[11px] font-mono text-ink-muted uppercase">Mode</div>
          <div className="text-sm font-mono text-primary uppercase mt-1">{teamMode}</div>
        </div>
      </div>

      <div className="flex items-center gap-1 border-b border-border-subtle pb-2">
        {(
          [
            { id: 'tree', label: t('companies_tab_tree'), icon: GitFork },
            { id: 'brands', label: t('companies_tab_brands'), icon: Palette },
            { id: 'team', label: t('companies_tab_team'), icon: Users },
          ] as const
        ).map((item) => {
          const Icon = item.icon;
          const active = tab === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => setTab(item.id)}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-medium transition-colors ${
                active
                  ? 'bg-primary-soft text-primary border border-primary/30'
                  : 'text-ink-secondary hover:bg-surface-2'
              }`}
            >
              <Icon size={14} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </div>

      {showOrgForm && (
        <form
          onSubmit={(e) => void createOrg(e)}
          className="p-4 rounded-lg bg-surface-2 border border-primary/40 flex flex-col gap-3"
        >
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <input
              type="text"
              value={orgName}
              onChange={(e) => setOrgName(e.target.value)}
              placeholder="Company name (e.g. Nile Labs Holding)"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            />
            <select
              value={orgType}
              onChange={(e) => setOrgType(e.target.value)}
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            >
              <option value="holding">Holding Group</option>
              <option value="mother">Mother Company</option>
              <option value="subsidiary">Subsidiary</option>
              <option value="sister">Sister Company</option>
              <option value="studio">Studio</option>
            </select>
            <select
              value={parentOrgId}
              onChange={(e) => setParentOrgId(e.target.value)}
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            >
              <option value="">No parent (Top-level)</option>
              {orgs.map((o) => (
                <option key={o.id} value={o.id}>
                  Parent: {o.name}
                </option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <input
              type="text"
              value={orgDesc}
              onChange={(e) => setOrgDesc(e.target.value)}
              placeholder="Mission / Legal entity summary"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            />
            <input
              type="text"
              dir="ltr"
              value={orgGithub}
              onChange={(e) => setOrgGithub(e.target.value)}
              placeholder="GitHub Org (e.g. nile-labs)"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
            />
            <input
              type="text"
              dir="ltr"
              value={orgHf}
              onChange={(e) => setOrgHf(e.target.value)}
              placeholder="Hugging Face Org"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
            />
          </div>
          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={() => setShowOrgForm(false)}
              className="px-3 py-1.5 rounded bg-surface-3 text-xs text-ink-secondary"
            >
              {t('action_cancel')}
            </button>
            <button type="submit" className="px-4 py-1.5 rounded bg-success text-on-primary text-xs font-medium">
              {t('action_save')}
            </button>
          </div>
        </form>
      )}

      {tab === 'tree' && (
        <div className="flex flex-col gap-4">
          {(treeData?.tree ?? []).length === 0 ? (
            <div className="p-6 rounded-lg bg-surface-2 border border-border-subtle text-center text-xs text-ink-secondary">
              No companies created yet. Create a Holding, Mother Company, Subsidiary, or Studio above.
            </div>
          ) : (
            <div className="flex flex-col gap-3">{(treeData?.tree ?? []).map((n) => renderOrgNode(n))}</div>
          )}

          {orgs.length >= 2 && (
            <form
              onSubmit={(e) => void linkCompanies(e)}
              className="p-3 rounded-lg bg-surface-2 border border-border-subtle flex flex-wrap items-center gap-2"
            >
              <span className="text-xs font-medium text-ink-primary">{t('companies_add_sister_btn')}:</span>
              <select
                value={sisterSource}
                onChange={(e) => setSisterSource(e.target.value)}
                className="px-2 py-1 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              >
                {orgs.map((o) => (
                  <option key={o.id} value={o.id}>
                    {o.name}
                  </option>
                ))}
              </select>
              <select
                value={relType}
                onChange={(e) => setRelType(e.target.value)}
                className="px-2 py-1 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              >
                <option value="sister_of">sister_of</option>
                <option value="shared_services">shared_services</option>
                <option value="spin_off">spin_off</option>
              </select>
              <select
                value={sisterTarget}
                onChange={(e) => setSisterTarget(e.target.value)}
                className="px-2 py-1 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              >
                {orgs.map((o) => (
                  <option key={o.id} value={o.id}>
                    {o.name}
                  </option>
                ))}
              </select>
              <button type="submit" className="px-3 py-1 rounded bg-primary text-on-primary text-xs font-medium">
                Link
              </button>
            </form>
          )}

          {relationships.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {relationships.map((r) => (
                <span
                  key={r.id}
                  dir="ltr"
                  className="px-2.5 py-1 rounded bg-surface-2 border border-border-subtle font-mono text-[11px] text-ink-secondary"
                >
                  {r.source_org_id} · {r.relation_type} → {r.target_org_id}
                </span>
              ))}
            </div>
          )}
        </div>
      )}

      {tab === 'brands' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <form
            onSubmit={(e) => void createBrand(e)}
            className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-3"
          >
            <h2 className="text-sm font-medium text-ink-primary">{t('brands_new_btn')}</h2>
            <select
              value={brandOrgId}
              onChange={(e) => setBrandOrgId(e.target.value)}
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            >
              <option value="">Select Company</option>
              {orgs.map((o) => (
                <option key={o.id} value={o.id}>
                  {o.name} ({o.org_type})
                </option>
              ))}
            </select>
            <input
              type="text"
              value={brandName}
              onChange={(e) => setBrandName(e.target.value)}
              placeholder="Brand Name"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            />
            <input
              type="text"
              value={brandTagline}
              onChange={(e) => setBrandTagline(e.target.value)}
              placeholder={t('brands_tagline')}
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            />
            <div className="grid grid-cols-2 gap-3">
              <label className="flex items-center justify-between px-3 py-2 rounded bg-surface-1 border border-border-subtle text-xs">
                <span>{t('brands_primary_color')}</span>
                <input type="color" value={brandPrimary} onChange={(e) => setBrandPrimary(e.target.value)} />
              </label>
              <label className="flex items-center justify-between px-3 py-2 rounded bg-surface-1 border border-border-subtle text-xs">
                <span>{t('brands_accent_color')}</span>
                <input type="color" value={brandAccent} onChange={(e) => setBrandAccent(e.target.value)} />
              </label>
            </div>
            <div className="grid grid-cols-2 gap-3" dir="ltr">
              <input
                type="text"
                value={brandFontDisplay}
                onChange={(e) => setBrandFontDisplay(e.target.value)}
                placeholder="Display font (e.g. Space Grotesk)"
                className="px-3 py-2 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
              />
              <input
                type="text"
                value={brandFontMono}
                onChange={(e) => setBrandFontMono(e.target.value)}
                placeholder="Mono font (e.g. JetBrains Mono)"
                className="px-3 py-2 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
              />
            </div>
            <input
              type="url"
              dir="ltr"
              value={brandWebsite}
              onChange={(e) => setBrandWebsite(e.target.value)}
              placeholder="Brand website URL (optional)"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
            />
            <input
              type="text"
              value={brandBanned}
              onChange={(e) => setBrandBanned(e.target.value)}
              placeholder={`${t('brands_voice_banned')} (comma separated)`}
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
            />
            <textarea
              rows={2}
              dir="ltr"
              value={brandLogoSvg}
              onChange={(e) => setBrandLogoSvg(e.target.value)}
              className="p-2 rounded bg-surface-1 border border-border-subtle font-mono text-[11px] text-ink-primary"
            />
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-xs text-ink-secondary">
                <span>{t('brands_logo_preview')}:</span>
                <span
                  className="w-8 h-8 inline-flex items-center justify-center rounded border border-border-subtle overflow-hidden"
                  dangerouslySetInnerHTML={{ __html: brandLogoSvg }}
                />
              </div>
              <button type="submit" className="px-4 py-1.5 rounded bg-primary text-on-primary text-xs font-medium">
                {t('action_save')}
              </button>
            </div>
          </form>

          <div className="flex flex-col gap-2.5">
            {brands.map((b) => (
              <div
                key={b.id}
                className="p-3 rounded-lg bg-surface-2 border border-border-subtle flex items-center justify-between gap-3"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <span
                    className="w-8 h-8 rounded border border-border-subtle inline-flex items-center justify-center shrink-0 overflow-hidden"
                    dangerouslySetInnerHTML={{ __html: b.logo_svg || '' }}
                  />
                  <div className="min-w-0">
                    <div className="font-medium text-sm text-ink-primary truncate">{b.name}</div>
                    <div className="text-xs text-ink-secondary truncate">{b.tagline}</div>
                  </div>
                </div>
                <div className="flex items-center gap-2 shrink-0" dir="ltr">
                  <span className="w-4 h-4 rounded-full border border-border-subtle" style={{ backgroundColor: b.primary_color }} />
                  <span className="w-4 h-4 rounded-full border border-border-subtle" style={{ backgroundColor: b.accent_color }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'team' && (
        <div className="flex flex-col gap-4">
          <div className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <ShieldCheck size={16} className="text-primary" />
              <span className="text-sm font-medium text-ink-primary">
                {teamMode === 'solo' ? t('team_mode_solo') : t('team_mode_team')}
              </span>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => void toggleTeamMode('solo', 'solo_instant')}
                className={`px-3 py-1.5 rounded text-xs font-medium ${
                  teamMode === 'solo' ? 'bg-primary text-on-primary' : 'bg-surface-3 text-ink-secondary'
                }`}
              >
                {t('team_mode_solo')}
              </button>
              <button
                type="button"
                onClick={() => void toggleTeamMode('team', 'require_lead_approval')}
                className={`px-3 py-1.5 rounded text-xs font-medium ${
                  teamMode === 'team' ? 'bg-primary text-on-primary' : 'bg-surface-3 text-ink-secondary'
                }`}
              >
                {t('team_mode_team')}
              </button>
              <span dir="ltr" className="font-mono text-[11px] text-ink-muted">
                policy: {approvalPolicy}
              </span>
            </div>
          </div>

          <form
            onSubmit={(e) => void addMember(e)}
            className="p-3 rounded-lg bg-surface-2 border border-border-subtle flex flex-wrap items-center gap-2"
          >
            <input
              type="text"
              value={memberName}
              onChange={(e) => setMemberName(e.target.value)}
              placeholder="Member name"
              className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
            />
            <input
              type="email"
              dir="ltr"
              value={memberEmail}
              onChange={(e) => setMemberEmail(e.target.value)}
              placeholder="email@company.com"
              className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
            />
            <select
              value={memberRole}
              onChange={(e) => setMemberRole(e.target.value)}
              className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
            >
              <option value="owner">Owner</option>
              <option value="admin">Admin</option>
              <option value="lead">Lead</option>
              <option value="engineer">Engineer</option>
              <option value="designer">Designer</option>
              <option value="viewer">Viewer</option>
            </select>
            <select
              value={memberScopeType}
              onChange={(e) => setMemberScopeType(e.target.value)}
              className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
            >
              <option value="global">Global</option>
              <option value="org">Company</option>
              <option value="brand">Brand</option>
              <option value="product">Product</option>
            </select>
            <button type="submit" className="px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium">
              {t('team_add_member')}
            </button>
          </form>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div className="p-3 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2">
              <div className="text-xs font-medium text-ink-primary">Workspace Members ({members.length})</div>
              {members.map((m) => (
                <div key={m.id} className="flex items-center justify-between text-xs py-1 border-b border-border-subtle last:border-0">
                  <div>
                    <span className="font-medium text-ink-primary">{m.display_name}</span>
                    <span dir="ltr" className="ms-2 font-mono text-[10px] text-primary uppercase">
                      {m.role}
                    </span>
                  </div>
                  {m.id !== 'owner_local' && (
                    <button
                      type="button"
                      onClick={() => void deleteMember(m.id)}
                      className="text-ink-muted hover:text-danger"
                    >
                      <Trash2 size={12} />
                    </button>
                  )}
                </div>
              ))}
            </div>

            <div className="p-3 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2">
              <div className="text-xs font-medium text-ink-primary">{t('team_audit_heading')}</div>
              {auditLog.slice(0, 8).map((a) => (
                <div key={a.id} dir="ltr" className="font-mono text-[11px] text-ink-secondary flex justify-between gap-2">
                  <span className="truncate">
                    {a.actor_id} · {a.action} ({a.target_type}:{a.target_id})
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
