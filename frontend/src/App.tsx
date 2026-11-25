import { Suspense, lazy, useEffect } from 'react';
import { AppShell } from './components/shell/AppShell';
import { CommandPalette } from './components/shell/CommandPalette';
import { ProInspectorDrawer } from './components/l3-inspector/ProInspectorDrawer';
import { FactoryFloorView } from './components/l0-decision/FactoryFloorView';
import { ReleaseCompleteModal } from './components/l0-decision/ReleaseCompleteModal';
import { useCockpitStore } from './store/useCockpitStore';

const MyProductsHomeView = lazy(() =>
  import('./components/l0-decision/MyProductsHomeView').then((m) => ({ default: m.MyProductsHomeView })),
);
const CompaniesBrandsView = lazy(() =>
  import('./components/l0-decision/CompaniesBrandsView').then((m) => ({ default: m.CompaniesBrandsView })),
);
const ProductWorkspaceView = lazy(() =>
  import('./components/l0-decision/ProductWorkspaceView').then((m) => ({ default: m.ProductWorkspaceView })),
);
const ProjectsTableView = lazy(() =>
  import('./components/l0-decision/ProjectsTableView').then((m) => ({ default: m.ProjectsTableView })),
);
const MissionFormView = lazy(() =>
  import('./components/l0-decision/MissionFormView').then((m) => ({ default: m.MissionFormView })),
);
const ProjectDetailView = lazy(() =>
  import('./components/l0-decision/ProjectDetailView').then((m) => ({ default: m.ProjectDetailView })),
);
const ArchitectureCanvasView = lazy(() =>
  import('./components/l1-canvas/ArchitectureCanvasView').then((m) => ({ default: m.ArchitectureCanvasView })),
);
const VisualStudioView = lazy(() =>
  import('./components/l1-canvas/VisualStudioView').then((m) => ({ default: m.VisualStudioView })),
);
const HardwareStudioView = lazy(() =>
  import('./components/l1-canvas/HardwareStudioView').then((m) => ({ default: m.HardwareStudioView })),
);
const KnowledgeStudioView = lazy(() =>
  import('./components/l1-canvas/KnowledgeStudioView').then((m) => ({ default: m.KnowledgeStudioView })),
);
const WorkflowsGanttView = lazy(() =>
  import('./components/l2-workflows/WorkflowsGanttView').then((m) => ({ default: m.WorkflowsGanttView })),
);
const AgentSwarmView = lazy(() =>
  import('./components/l2-workflows/AgentSwarmView').then((m) => ({ default: m.AgentSwarmView })),
);
const ToolHubView = lazy(() =>
  import('./components/l2-workflows/ToolHubView').then((m) => ({ default: m.ToolHubView })),
);
const BifrostRouterView = lazy(() =>
  import('./components/l2-workflows/BifrostRouterView').then((m) => ({ default: m.BifrostRouterView })),
);
const IntegrationsHubView = lazy(() =>
  import('./components/l2-workflows/IntegrationsHubView').then((m) => ({ default: m.IntegrationsHubView })),
);
const MindComputeView = lazy(() =>
  import('./components/subsystems/MindComputeView').then((m) => ({ default: m.MindComputeView })),
);
const GenesisStudioView = lazy(() =>
  import('./components/subsystems/GenesisStudioView').then((m) => ({ default: m.GenesisStudioView })),
);
const AegisOpsView = lazy(() =>
  import('./components/subsystems/AegisOpsView').then((m) => ({ default: m.AegisOpsView })),
);
const RemoteFleetView = lazy(() =>
  import('./components/subsystems/RemoteFleetView').then((m) => ({ default: m.RemoteFleetView })),
);
const GatesVerificationView = lazy(() =>
  import('./components/l3-inspector/GatesVerificationView').then((m) => ({ default: m.GatesVerificationView })),
);
const SettingsView = lazy(() =>
  import('./components/settings/SettingsView').then((m) => ({ default: m.SettingsView })),
);
const OnboardingWizard = lazy(() =>
  import('./components/onboarding/OnboardingWizard').then((m) => ({ default: m.OnboardingWizard })),
);
const MobileCompanionView = lazy(() =>
  import('./components/mobile/MobileCompanionView').then((m) => ({ default: m.MobileCompanionView })),
);

export function App() {
  const { route, theme, locale, selectedProjectId, refreshCockpit } = useCockpitStore();

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    document.documentElement.lang = locale;
    document.documentElement.dir = locale.startsWith('ar') ? 'rtl' : 'ltr';
  }, [theme, locale]);

  useEffect(() => {
    void refreshCockpit();
  }, [refreshCockpit]);

  return (
    <AppShell>
      <CommandPalette />
      <ProInspectorDrawer />
      <ReleaseCompleteModal />
      <Suspense fallback={<div className="p-6 font-mono text-xs text-ink-muted">Loading PraXis view...</div>}>
        {route === 'my-products' && <MyProductsHomeView />}
        {route === 'companies' && <CompaniesBrandsView />}
        {route === 'product-workspace' && <ProductWorkspaceView />}
        {route === 'factory-floor' && <FactoryFloorView />}
        {route === 'projects' &&
          (selectedProjectId === '__new__' ? (
            <MissionFormView />
          ) : selectedProjectId ? (
            <ProjectDetailView projectId={selectedProjectId} />
          ) : (
            <ProjectsTableView />
          ))}
        {route === 'architecture' && <ArchitectureCanvasView />}
        {route === 'studio' && <VisualStudioView />}
        {route === 'hardware' && <HardwareStudioView />}
        {route === 'workflows' && <WorkflowsGanttView />}
        {route === 'swarm' && <AgentSwarmView />}
        {route === 'tools' && <ToolHubView />}
        {route === 'bifrost' && <BifrostRouterView />}
        {route === 'integrations' && <IntegrationsHubView />}
        {route === 'knowledge' && <KnowledgeStudioView />}
        {route === 'mind' && <MindComputeView />}
        {route === 'genesis' && <GenesisStudioView />}
        {route === 'aegis' && <AegisOpsView />}
        {route === 'remote' && <RemoteFleetView />}
        {route === 'gates' && <GatesVerificationView />}
        {route === 'settings' && <SettingsView />}
        {route === 'onboarding' && <OnboardingWizard />}
        {route === 'mobile-app' && <MobileCompanionView />}
      </Suspense>
    </AppShell>
  );
}

export default App;
