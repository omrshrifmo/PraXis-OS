import { useEffect } from 'react';
import { FactoryFloorView } from './components/l0-decision/FactoryFloorView';
import { ArchitectureCanvasView } from './components/l1-canvas/ArchitectureCanvasView';
import { HardwareStudioView } from './components/l1-canvas/HardwareStudioView';
import { KnowledgeStudioView } from './components/l1-canvas/KnowledgeStudioView';
import { VisualStudioView } from './components/l1-canvas/VisualStudioView';
import { ToolHubView } from './components/l2-workflows/ToolHubView';
import { WorkflowsGanttView } from './components/l2-workflows/WorkflowsGanttView';
import { GatesVerificationView } from './components/l3-inspector/GatesVerificationView';
import { ProInspectorDrawer } from './components/l3-inspector/ProInspectorDrawer';
import { MobileCompanionView } from './components/mobile/MobileCompanionView';
import { OnboardingWizard } from './components/onboarding/OnboardingWizard';
import { SettingsView } from './components/settings/SettingsView';
import { AppShell } from './components/shell/AppShell';
import { CommandPalette } from './components/shell/CommandPalette';
import { applyLocaleToDocument } from './lib/i18n';
import { useCockpitStore } from './store/useCockpitStore';

export function App() {
  const { route, theme, locale, refreshCockpit } = useCockpitStore();

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    applyLocaleToDocument(locale);
    void refreshCockpit();
  }, [locale, refreshCockpit, theme]);

  return (
    <AppShell>
      <CommandPalette />
      <ProInspectorDrawer />
      {route === 'factory-floor' && <FactoryFloorView />}
      {route === 'architecture' && <ArchitectureCanvasView />}
      {route === 'studio' && <VisualStudioView />}
      {route === 'hardware' && <HardwareStudioView />}
      {route === 'workflows' && <WorkflowsGanttView />}
      {route === 'tools' && <ToolHubView />}
      {route === 'knowledge' && <KnowledgeStudioView />}
      {route === 'gates' && <GatesVerificationView />}
      {route === 'settings' && <SettingsView />}
      {route === 'onboarding' && <OnboardingWizard />}
      {route === 'mobile-app' && <MobileCompanionView />}
    </AppShell>
  );
}

export default App;
