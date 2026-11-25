import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { ProjectsTableView } from '../components/l0-decision/ProjectsTableView';
import { MissionFormView } from '../components/l0-decision/MissionFormView';
import { ProjectDetailView } from '../components/l0-decision/ProjectDetailView';
import { ReleaseCompleteModal } from '../components/l0-decision/ReleaseCompleteModal';
import { KnowledgeStudioView } from '../components/l1-canvas/KnowledgeStudioView';
import { AgentSwarmView } from '../components/l2-workflows/AgentSwarmView';
import { ToolHubView } from '../components/l2-workflows/ToolHubView';
import { BifrostRouterView } from '../components/l2-workflows/BifrostRouterView';
import { IntegrationsHubView } from '../components/l2-workflows/IntegrationsHubView';
import { MindComputeView } from '../components/subsystems/MindComputeView';
import { GenesisStudioView } from '../components/subsystems/GenesisStudioView';
import { AegisOpsView } from '../components/subsystems/AegisOpsView';
import { RemoteFleetView } from '../components/subsystems/RemoteFleetView';
import { GatesVerificationView } from '../components/l3-inspector/GatesVerificationView';
import { OnboardingWizard } from '../components/onboarding/OnboardingWizard';
import { MyProductsHomeView } from '../components/l0-decision/MyProductsHomeView';
import { CompaniesBrandsView } from '../components/l0-decision/CompaniesBrandsView';
import { ProductWorkspaceView } from '../components/l0-decision/ProductWorkspaceView';
import { SettingsView } from '../components/settings/SettingsView';
import { AppShell } from '../components/shell/AppShell';
import { useCockpitStore } from '../store/useCockpitStore';

function mockFetch(payload: unknown = {}) {
  return vi.fn().mockResolvedValue({
    ok: true,
    json: async () => payload,
  } as Response);
}

describe('PraXis OS v4.1 Phase 5 Views & Interactive CRUD', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    vi.stubGlobal('fetch', mockFetch({}));
    useCockpitStore.setState({
      route: 'factory-floor',
      selectedProjectId: null,
      releaseModalMissionId: null,
    });
  });

  it('01. ProjectsTableView renders missions from /api/v4/projects and new-mission trigger', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetch({
        projects: [{ id: 'm1', title: 'Core Build', status: 'shipped', progress_pct: 100, gates_passed: 12 }],
      }),
    );
    render(<ProjectsTableView />);
    await waitFor(() => expect(screen.getByText('Core Build')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /New Mission/i }));
    expect(useCockpitStore.getState().selectedProjectId).toBe('__new__');
  });

  it('02. MissionFormView renders form inputs and submits mission', async () => {
    const fetchSpy = mockFetch({ id: 'm2', title: 'Alpha Launch' });
    vi.stubGlobal('fetch', fetchSpy);
    const { container } = render(<MissionFormView />);
    const input = screen.getByPlaceholderText(/Orderix Multi-Branch Checkout/i);
    fireEvent.change(input, { target: { value: 'Alpha Launch' } });
    const textarea = container.querySelector('textarea') as HTMLTextAreaElement;
    fireEvent.change(textarea, { target: { value: 'Build Alpha Launch pipeline' } });
    const form = container.querySelector('form') as HTMLFormElement;
    fireEvent.submit(form);
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/projects', expect.anything()));
  });

  it('03. ProjectDetailView renders selected project details and actions', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetch({
        project: { id: 'm1', title: 'Detail Mission', status: 'running', gates_passed: 12, progress_pct: 60 },
        events: [],
        artifacts: [],
      }),
    );
    render(<ProjectDetailView projectId="m1" />);
    await waitFor(() => expect(screen.getByDisplayValue('Detail Mission')).toBeTruthy());
  });

  it('04. ReleaseCompleteModal renders when releaseModalMissionId is set and closes cleanly', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetch({ mission_id: 'm1', gates_passed: 12, gates_total: 12, artifacts: [] }),
    );
    useCockpitStore.setState({
      releaseModalMissionId: 'm1',
      missions: [
        {
          id: 'm1',
          title: 'Ship Ready',
          objective: 'Ship v4.1.0',
          preset: 'saas',
          autonomy_tier: 'balanced',
          status: 'shipped',
          slsa_level: 3,
          provenance_hash: 'sha256:abc',
          launch_url: null,
        },
      ],
    });
    render(<ReleaseCompleteModal />);
    await waitFor(() => expect(screen.getByText(/12\/12/)).toBeTruthy());
    const closeBtn = screen.getAllByRole('button')[0];
    fireEvent.click(closeBtn);
    expect(useCockpitStore.getState().releaseModalMissionId).toBeNull();
  });

  it('05. KnowledgeStudioView switches across FTS5, Notebooks, Interpreter, and Skills tabs', () => {
    vi.stubGlobal('fetch', mockFetch({ items: [], notebooks: [] }));
    render(<KnowledgeStudioView />);
    fireEvent.click(screen.getByRole('button', { name: /Jupyter/i }));
    expect(screen.getByText(/Create or Import \.ipynb/i)).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Code Interpreter/i }));
    expect(screen.getByRole('button', { name: /Execute Python/i })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Skills & Instructions/i }));
    expect(screen.getByText(/Agent Skills/i)).toBeTruthy();
  });

  it('06. KnowledgeStudioView Code Interpreter invokes /api/v4/interpreter/run', async () => {
    const fetchSpy = mockFetch({ ok: true, stdout: 'hello praxis', duration_ms: 4 });
    vi.stubGlobal('fetch', fetchSpy);
    render(<KnowledgeStudioView />);
    fireEvent.click(screen.getByRole('button', { name: /Code Interpreter/i }));
    fireEvent.click(screen.getByRole('button', { name: /Execute Python/i }));
    await waitFor(() => expect(screen.getByText(/hello praxis/i)).toBeTruthy());
  });

  it('07. AgentSwarmView renders 22-genome dispatch form and fetches genomes', async () => {
    vi.stubGlobal('fetch', mockFetch({ genomes: [{ id: 'systems-architect', role: 'Architect', tier: 'core' }] }));
    render(<AgentSwarmView />);
    await waitFor(() => expect(screen.getByText('systems-architect')).toBeTruthy());
  });

  it('08. ToolHubView switches to 300+ Tool Catalog tab and displays catalog tools', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetch({
        total: 348,
        detected: 93,
        tools: [{ id: 'hermes', name: 'Hermes Agent', slot: 'slot_03_agents', installed: false, command: 'hermes' }],
      }),
    );
    render(<ToolHubView />);
    fireEvent.click(screen.getByRole('button', { name: /300\+ Tool Catalog/i }));
    await waitFor(() => expect(screen.getByText('Hermes Agent')).toBeTruthy());
  });

  it('09. BifrostRouterView renders Cloud GPU, WebChats, Local AI, and Tier0 Mind tabs', async () => {
    vi.stubGlobal('fetch', mockFetch({ providers: [{ id: 'groq', name: 'Groq', free_tier: true }], webchats: [], servers: [] }));
    render(<BifrostRouterView />);
    expect(screen.getByRole('button', { name: /Cloud AI & GPU/i })).toBeTruthy();
    expect(screen.getByRole('button', { name: /WebChats/i })).toBeTruthy();
    expect(screen.getByRole('button', { name: /Local AI/i })).toBeTruthy();
  });

  it('10. IntegrationsHubView renders MCP, ACP, Webhooks, Plugins tabs cleanly', async () => {
    vi.stubGlobal('fetch', mockFetch({ items: [] }));
    render(<IntegrationsHubView />);
    expect(screen.getByRole('button', { name: /MCP/i })).toBeTruthy();
    expect(screen.getByRole('button', { name: /ACP/i })).toBeTruthy();
    expect(screen.getByRole('button', { name: /Webhooks/i })).toBeTruthy();
    expect(screen.getByRole('button', { name: /Plugins/i })).toBeTruthy();
  });

  it('11. MindComputeView lists Tier 0 engines and runs probe', async () => {
    vi.stubGlobal('fetch', mockFetch({ engines: [{ id: 'z3_smt', name: 'Z3 SMT Solver', tier: 'tier0', available: true }] }));
    render(<MindComputeView />);
    await waitFor(() => expect(screen.getByText('Z3 SMT Solver')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /Run Benchmark/i }));
    await waitFor(() => expect(screen.getByText(/z3_smt/i)).toBeTruthy());
  });

  it('12. GenesisStudioView loads cartridges and triggers SpecKit generator', async () => {
    const fetchSpy = mockFetch({ cartridges: [{ id: 'saas', name: 'SaaS Factory', domain: 'B2B' }], spec_ready: true });
    vi.stubGlobal('fetch', fetchSpy);
    render(<GenesisStudioView />);
    await waitFor(() => expect(screen.getByText('SaaS Factory')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /Generate SpecKit/i }));
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/genesis/spec', expect.anything()));
  });

  it('13. AegisOpsView renders Scheduled Automations and 5 Lifecycle Hooks', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetch({
        automations: [{ id: 'a1', name: 'Nightly Gates', cron_expr: '0 2 * * *', command: 'praxis gates', enabled: true }],
        hooks: [{ id: 'PreToolUse', name: 'PreToolUse', enabled: true }],
      }),
    );
    render(<AegisOpsView />);
    await waitFor(() => expect(screen.getByText('Nightly Gates')).toBeTruthy());
    expect(screen.getByText('PreToolUse')).toBeTruthy();
  });

  it('14. RemoteFleetView renders node CRUD and 15s Pair PIN generator', async () => {
    const fetchSpy = mockFetch({ items: [{ id: 'n1', name: 'cachy-node', kind: 'tailscale' }], pin: '731904' });
    vi.stubGlobal('fetch', fetchSpy);
    render(<RemoteFleetView />);
    await waitFor(() => expect(screen.getByText('cachy-node')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /Generate 15s Pair PIN/i }));
    await waitFor(() => expect(screen.getByText(/731904/)).toBeTruthy());
  });

  it('15. GatesVerificationView toggles collapsible Gate 06/07/08 diagnostic drawers', () => {
    useCockpitStore.setState({
      gates: [
        { id: 6, name: 'Browser/UI', description: 'WCAG AA', passed: true, score: 1.0 },
        { id: 7, name: 'Performance', description: 'RSS <= 64MB', passed: true, score: 1.0 },
        { id: 8, name: 'Security', description: 'Gitleaks', passed: true, score: 1.0 },
      ],
    });
    render(<GatesVerificationView />);
    expect(screen.getByText(/Arabic RTL & WCAG 2\.1 AA Matrix/i)).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /GATE 07/i }));
    expect(screen.getByText(/Latency & Footprint Telemetry/i)).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /GATE 08/i }));
    expect(screen.getByText(/CycloneDX SBOM & Secrets Scan/i)).toBeTruthy();
  });

  it('16. OnboardingWizard walks through all 4 setup steps cleanly', async () => {
    vi.stubGlobal('fetch', mockFetch({ detected_adapters: 93, total: 348, active_provider: 'ollama', pin: '123456' }));
    render(<OnboardingWizard />);
    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    expect(screen.getByText(/STEP 2 \/ 4/i)).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    expect(screen.getByText(/STEP 3 \/ 4/i)).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    expect(screen.getByText(/STEP 4 \/ 4/i)).toBeTruthy();
  });

  it('17. Zero <img> tags or forbidden lh3 URLs across all Phase 5 views', () => {
    const { container } = render(
      <div>
        <MindComputeView />
        <GenesisStudioView />
        <AegisOpsView />
        <RemoteFleetView />
      </div>,
    );
    expect(container.querySelector('img')).toBeNull();
    expect(container.innerHTML).not.toContain(['lh3', 'googleusercontent', 'com'].join('.'));
  });

  it('18. AgentSwarmView dispatches a selected genome mission', async () => {
    const fetchSpy = mockFetch({ genomes: [{ id: 'goldfish-reviewer', role: 'Reviewer', tier: 'core' }], dispatched: true });
    vi.stubGlobal('fetch', fetchSpy);
    render(<AgentSwarmView />);
    await waitFor(() => expect(screen.getByText('goldfish-reviewer')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /^Dispatch$/i }));
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/swarm/goldfish-reviewer/dispatch', expect.anything()));
  });

  it('19. BifrostRouterView switches to Local AI tab and displays server', async () => {
    const fetchSpy = mockFetch({
      providers: [],
      webchats: [],
      servers: [{ id: 'ollama', name: 'Ollama', port: 11434, online: true, status: 'online', models: ['qwen2.5-coder:1.5b'] }],
    });
    vi.stubGlobal('fetch', fetchSpy);
    render(<BifrostRouterView />);
    fireEvent.click(screen.getByRole('button', { name: /Local AI/i }));
    await waitFor(() => expect(screen.getByText(/Ollama/i)).toBeTruthy());
  });

  it('20. IntegrationsHubView switches across MCP, ACP, Webhooks, and Plugins', async () => {
    vi.stubGlobal('fetch', mockFetch({ items: [] }));
    render(<IntegrationsHubView />);
    fireEvent.click(screen.getByRole('button', { name: /ACP/i }));
    expect(screen.getByRole('button', { name: /ACP/i })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Webhooks/i }));
    expect(screen.getByRole('button', { name: /Webhooks/i })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Plugins/i }));
    expect(screen.getByRole('button', { name: /Plugins/i })).toBeTruthy();
  });

  it('21. GenesisStudioView triggers SEO/AEO/GEO audit endpoint', async () => {
    const fetchSpy = mockFetch({ cartridges: [{ id: 'saas', name: 'SaaS', domain: 'B2B' }], score: 98 });
    vi.stubGlobal('fetch', fetchSpy);
    render(<GenesisStudioView />);
    fireEvent.click(screen.getByRole('button', { name: /SEO \/ AEO \/ GEO Audit/i }));
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/genesis/audit', expect.anything()));
  });

  it('22. ProjectDetailView triggers ReleaseCompleteModal when Ship action is clicked', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetch({
        project: { id: 'm9', title: 'Ship Candidate', status: 'running', gates_passed: 12, progress_pct: 90 },
        events: [],
        artifacts: [],
      }),
    );
    render(<ProjectDetailView projectId="m9" />);
    await waitFor(() => expect(screen.getByDisplayValue('Ship Candidate')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /Ship/i }));
    expect(useCockpitStore.getState().releaseModalMissionId).toBe('m9');
  });

  it('23. MyProductsHomeView renders hardware profile pill and Build New Product flow', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetch({
        runs: [{ id: 'run_1', title: 'Invoice App', intent: 'Build invoices', stage: 'preview', status: 'awaiting_ship', branch_name: 'praxis/run_1', workspace_path: '/tmp/inv' }],
        active_profile: 'ultra_lite',
        spec: { label: 'Ultra-Lite', daemon_ram_target_mb: 40, max_parallel_workers: 2 },
        hardware: { cpu_cores: 2, ram_total_gb: 4 },
      }),
    );
    render(<MyProductsHomeView />);
    await waitFor(() => expect(screen.getByText('Invoice App')).toBeTruthy());
    expect(screen.getByText(/ULTRA_LITE/i)).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Build New Product/i }));
    expect(screen.getByPlaceholderText(/InvoiceFlow API/i)).toBeTruthy();
  });

  it('24. ProductWorkspaceView renders 5-step studio, timeline, and live preview', async () => {
    useCockpitStore.setState({ selectedRunId: 'run_1' });
    vi.stubGlobal(
      'fetch',
      mockFetch({
        run: { id: 'run_1', title: 'Studio App', intent: 'Demo', workspace_path: '/tmp/s', branch_name: 'praxis/run_1', stage: 'preview', status: 'awaiting_ship', preview_url: 'http://127.0.0.1:9999/' },
        steps: [{ id: 's1', step_index: 1, stage: 'plan', title: 'Generated PRODUCT_SPEC.json', status: 'completed', detail: '', output_log: '', duration_ms: 5 }],
        artifacts: [{ id: 'a1', kind: 'source', path: 'app/main.py', summary: 'main' }],
        preview_alive: true,
      }),
    );
    render(<ProductWorkspaceView />);
    await waitFor(() => expect(screen.getByText('Studio App')).toBeTruthy());
    expect(screen.getByTitle('Preview Studio App')).toBeTruthy();
  });

  it('25. IntegrationsHubView renders GitHub & Hugging Face hardware-aware tabs', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetch({
        authenticated: false,
        models: [{ id: 'Qwen/Qwen2.5-Coder-1.5B-GGUF', downloads: 100, est_ram_gb: 1.0, fits_hardware: true, recommendation: 'Fits local RAM' }],
        budget_gb: 4.0,
      }),
    );
    render(<IntegrationsHubView />);
    expect(screen.getByRole('button', { name: /^GitHub$/i })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /^Hugging Face$/i }));
    await waitFor(() => expect(screen.getByText(/Qwen2\.5-Coder-1\.5B-GGUF/i)).toBeTruthy());
  });

  it('26. SettingsView displays Hardware Adaptive Runtime Profile selector', async () => {
    const fetchSpy = mockFetch({ active_profile: 'ultra_lite', hardware: { cpu_cores: 2, ram_total_gb: 4 } });
    vi.stubGlobal('fetch', fetchSpy);
    render(<SettingsView />);
    const btn = await screen.findByRole('button', { name: /Ultra-Lite/i });
    fireEvent.click(btn);
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/system/profile', expect.anything()));
  });

  it('27. SettingsView renders Workspace Backups and creates backup cleanly', async () => {
    const fetchSpy = mockFetch({
      backups: [{ name: 'praxis_os_20261125.db', size_kb: 128.4, created_at: 1795550000 }],
      ok: true,
      name: 'praxis_os_new.db',
    });
    vi.stubGlobal('fetch', fetchSpy);
    render(<SettingsView />);
    await waitFor(() => expect(screen.getByText(/praxis_os_20261125\.db/i)).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /Create Backup Now/i }));
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/system/backups/create', expect.anything()));
  });

  it('28. SettingsView restores a selected backup cleanly', async () => {
    const fetchSpy = mockFetch({
      backups: [{ name: 'praxis_os_20261125.db', size_kb: 128.4, created_at: 1795550000 }],
      ok: true,
      restored_from: 'praxis_os_20261125.db',
    });
    vi.stubGlobal('fetch', fetchSpy);
    render(<SettingsView />);
    const restoreBtn = await screen.findByRole('button', { name: /Restore/i });
    fireEvent.click(restoreBtn);
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/system/backups/restore', expect.anything()));
  });

  it('29. SettingsView Check for Updates button probes latest release', async () => {
    const fetchSpy = mockFetch({ tag_name: 'v5.1.0' });
    vi.stubGlobal('fetch', fetchSpy);
    render(<SettingsView />);
    fireEvent.click(screen.getByRole('button', { name: /Check for Updates/i }));
    await waitFor(() => expect(screen.getByText(/v5\.1\.0/i)).toBeTruthy());
  });

  it('30. OnboardingWizard Step 1 shows Hardware Auto-Tune profile buttons', async () => {
    const fetchSpy = mockFetch({ active_profile: 'ultra_lite', hardware: { cpu_cores: 2, ram_total_gb: 4 } });
    vi.stubGlobal('fetch', fetchSpy);
    render(<OnboardingWizard />);
    const btn = await screen.findByRole('button', { name: /ultra-lite/i });
    fireEvent.click(btn);
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/system/profile', expect.anything()));
  });

  it('31. OnboardingWizard Step 2 triggers 1-Click GitHub Device Flow & Hugging Face auth', async () => {
    const fetchSpy = mockFetch({ ok: true, user_code: 'ABCD-1234', verification_uri: 'https://github.com/login/device', device_code: 'dev_1' });
    vi.stubGlobal('fetch', fetchSpy);
    render(<OnboardingWizard />);
    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    fireEvent.click(screen.getByRole('button', { name: /1-Click Device Login/i }));
    await waitFor(() => expect(screen.getByText(/ABCD-1234/)).toBeTruthy());
  });

  it('32. OnboardingWizard Step 4 displays Quick Starter product buttons', async () => {
    vi.stubGlobal('fetch', mockFetch({ ok: true, run: { id: 'run_starter' } }));
    render(<OnboardingWizard />);
    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    expect(screen.getByRole('button', { name: /My Web App/i })).toBeTruthy();
    expect(screen.getByRole('button', { name: /REST API Service/i })).toBeTruthy();
  });

  it('33. CompaniesBrandsView Tree tab renders company hierarchy and creates a new company', async () => {
    const fetchSpy = mockFetch({
      tree: [{ id: 'org_1', name: 'Nile Holding', org_type: 'holding', product_count: 2, brands: [], children: [] }],
      organizations: [{ id: 'org_1', name: 'Nile Holding', org_type: 'holding' }],
      relationships: [],
      brands: [],
      team_config: { mode: 'solo', approval_policy: 'solo_instant' },
      totals: { organizations: 1, brands: 0, relationships: 0, products: 2 },
    });
    vi.stubGlobal('fetch', fetchSpy);
    render(<CompaniesBrandsView />);
    await waitFor(() => expect(screen.getByText('Nile Holding')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /New Company/i }));
    fireEvent.change(screen.getByPlaceholderText(/Company name/i), { target: { value: 'Delta Labs' } });
    fireEvent.click(screen.getByRole('button', { name: /Save/i }));
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/orgs', expect.anything()));
  });

  it('34. CompaniesBrandsView Brand Studio creates a brand with inline SVG preview', async () => {
    const fetchSpy = mockFetch({
      tree: [],
      organizations: [{ id: 'org_1', name: 'Nile Holding', org_type: 'holding' }],
      relationships: [],
      brands: [{ id: 'br_1', org_id: 'org_1', name: 'NilePay', tagline: 'Fast', primary_color: '#3BA1E3', accent_color: '#8B5CF6', logo_svg: '<svg></svg>' }],
      team_config: { mode: 'solo', approval_policy: 'solo_instant' },
      totals: { organizations: 1, brands: 1, relationships: 0, products: 0 },
    });
    vi.stubGlobal('fetch', fetchSpy);
    render(<CompaniesBrandsView />);
    fireEvent.click(screen.getByRole('button', { name: /Brand Identity Studio/i }));
    await waitFor(() => expect(screen.getByText('NilePay')).toBeTruthy());
    fireEvent.change(screen.getByPlaceholderText('Brand Name'), { target: { value: 'NileCloud' } });
    fireEvent.click(screen.getByRole('button', { name: /Save/i }));
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/brands', expect.anything()));
  });

  it('35. CompaniesBrandsView Team tab toggles Solo/Team mode and adds members', async () => {
    const fetchSpy = mockFetch({
      tree: [],
      organizations: [],
      relationships: [],
      brands: [],
      team_config: { mode: 'solo', approval_policy: 'solo_instant' },
      members: [{ id: 'owner_local', display_name: 'Founder', role: 'owner', status: 'active' }],
      audit_log: [],
      totals: { organizations: 0, brands: 0, relationships: 0, products: 0 },
    });
    vi.stubGlobal('fetch', fetchSpy);
    render(<CompaniesBrandsView />);
    fireEvent.click(screen.getByRole('button', { name: /Team & Governance/i }));
    fireEvent.click(screen.getByRole('button', { name: /^Team Mode$/i }));
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/team/config', expect.anything()));
    fireEvent.change(screen.getByPlaceholderText('Member name'), { target: { value: 'Lead Engineer' } });
    fireEvent.click(screen.getByRole('button', { name: /Add Member/i }));
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/team/members', expect.anything()));
  });

  it('36. AppShell Global Context Switcher updates activeOrgId & activeBrandId', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetch({
        organizations: [{ id: 'org_x', name: 'Org X' }],
        brands: [{ id: 'br_x', org_id: 'org_x', name: 'Brand X' }],
      }),
    );
    render(
      <AppShell>
        <div>Body</div>
      </AppShell>,
    );
    const select = await screen.findByTestId('portfolio-context-select');
    await waitFor(() => expect(screen.getByText('Org X')).toBeTruthy());
    fireEvent.change(select, { target: { value: 'brand:br_x' } });
    expect(useCockpitStore.getState().activeOrgId).toBe('org_x');
    expect(useCockpitStore.getState().activeBrandId).toBe('br_x');
  });

  it('37. MyProductsHomeView renders Company & Brand badges and filters by activeOrgId', async () => {
    useCockpitStore.setState({ activeOrgId: 'org_1', activeBrandId: null });
    const fetchSpy = mockFetch({
      runs: [
        {
          id: 'run_1',
          title: 'Pay App',
          intent: 'Payments',
          stage: 'plan',
          status: 'planned',
          workspace_path: '/tmp/p',
          branch_name: 'main',
          org_id: 'org_1',
          brand_id: 'br_1',
        },
      ],
      organizations: [{ id: 'org_1', name: 'Nile Co' }],
      brands: [{ id: 'br_1', org_id: 'org_1', name: 'NilePay' }],
    });
    vi.stubGlobal('fetch', fetchSpy);
    render(<MyProductsHomeView />);
    await waitFor(() => expect(screen.getByText('Nile Co')).toBeTruthy());
    expect(screen.getByText('NilePay')).toBeTruthy();
    expect(fetchSpy).toHaveBeenCalledWith('/api/v4/factory/runs?org_id=org_1');
  });

  it('38. OnboardingWizard Step 4 submits optional company name on Finish', async () => {
    const fetchSpy = mockFetch({ ok: true });
    vi.stubGlobal('fetch', fetchSpy);
    render(<OnboardingWizard />);
    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    fireEvent.change(screen.getByPlaceholderText(/Nile Studio/i), { target: { value: 'Apex Studio' } });
    fireEvent.click(screen.getByRole('button', { name: /Launch Cockpit/i }));
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/v4/orgs', expect.anything()));
  });
});
