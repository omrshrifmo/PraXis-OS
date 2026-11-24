import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import { App } from '../App';
import { BrandMark } from '../components/BrandMark';
import { FactoryFloorView } from '../components/l0-decision/FactoryFloorView';
import { PeerEnginesView } from '../components/l2-workflows/PeerEnginesView';
import { ToolHubView } from '../components/l2-workflows/ToolHubView';
import enDict from '../locales/en.json';
import arDict from '../locales/ar-EG.json';

describe('PraXis OS v4.0 Canonical Shell, L0-L3 Surfaces & i18n', () => {
  it('enforces 100% i18n key parity and zero banned copy', () => {
    expect(Object.keys(enDict).sort()).toEqual(Object.keys(arDict).sort());
    expect(JSON.stringify(arDict)).not.toContain('بيزنسك');
    expect(JSON.stringify(enDict)).not.toMatch(/[\u0600-\u06FF]/);
  });

  it('renders canonical 24x24 inline SVG brand mark without img tags', () => {
    const { container } = render(<BrandMark size={24} />);
    expect(container.querySelector('svg')).not.toBeNull();
    expect(container.querySelector('img')).toBeNull();
  });

  it('switches themes and mirrors LTR/RTL cleanly', () => {
    render(<App />);
    const localeBtn = screen.getByTestId('locale-toggle');
    fireEvent.click(localeBtn);
    expect(document.documentElement.getAttribute('dir')).toBe('rtl');
    expect(document.documentElement.getAttribute('lang')).toBe('ar-EG');

    const themeSelect = screen.getByTestId('theme-select') as HTMLSelectElement;
    fireEvent.change(themeSelect, { target: { value: 'daylight-light' } });
    expect(document.documentElement.getAttribute('data-theme')).toBe('daylight-light');

    fireEvent.click(localeBtn);
    fireEvent.change(themeSelect, { target: { value: 'onyx-dark' } });
    expect(document.documentElement.getAttribute('dir')).toBe('ltr');
  });

  it('renders Factory Floor Start/End Bookend Gates & PeerEnginesView without human avatars', () => {
    const { container: c1 } = render(<FactoryFloorView />);
    expect(screen.getByTestId('start-gate-approve')).toBeTruthy();
    expect(screen.getByTestId('end-gate-ship')).toBeTruthy();
    expect(c1.querySelector('img')).toBeNull();

    const { container: c2 } = render(<PeerEnginesView />);
    expect(c2.textContent).toContain('Peer Engines');
    expect(c2.querySelectorAll('svg').length).toBeGreaterThan(0);
    expect(c2.querySelector('img')).toBeNull();
    expect(c2.innerHTML).not.toContain(['lh3', 'googleusercontent', 'com'].join('.'));

    const { container: c3 } = render(<ToolHubView />);
    const peerTab = within(c3).getByRole('button', { name: 'Peer Coding Engines' });
    fireEvent.click(peerTab);
    expect(c3.textContent).toContain('Registered Engines');
    expect(c3.querySelector('img')).toBeNull();
  });
});
