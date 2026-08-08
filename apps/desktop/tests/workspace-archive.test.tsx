/**
 * Archive control — Step 27.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render, fireEvent } from '@testing-library/react';
import { ArchiveControl } from '../src/renderer/workspaces/archive-control.js';

describe('ArchiveControl', () => {
  it('shows Archive button for active item', () => {
    const { getByRole } = render(<ArchiveControl type="project" name="Test" status="active" revision={1} id="p1" />);
    expect(getByRole('button', { name: /archive/i })).toBeInTheDocument();
  });

  it('shows Restore button for archived item', () => {
    const { getByRole } = render(<ArchiveControl type="project" name="Test" status="archived" revision={2} id="p1" />);
    expect(getByRole('button', { name: /restore/i })).toBeInTheDocument();
  });

  it('shows confirmation dialog on archive click', () => {
    const { getByRole, getByText } = render(<ArchiveControl type="project" name="My Project" status="active" revision={1} id="p1" />);
    fireEvent.click(getByRole('button', { name: /archive/i }));
    expect(getByText(/archiving does not delete data/i)).toBeInTheDocument();
  });

  it('archive confirmation explains workspace consequences', () => {
    const { getByRole, getByText } = render(<ArchiveControl type="project" name="My Project" status="active" revision={1} id="p1" />);
    fireEvent.click(getByRole('button', { name: /archive/i }));
    expect(getByText(/active workspaces/i)).toBeInTheDocument();
  });

  it('cancel closes confirmation', () => {
    const { getByRole, queryByText } = render(<ArchiveControl type="project" name="Test" status="active" revision={1} id="p1" />);
    fireEvent.click(getByRole('button', { name: /archive/i }));
    fireEvent.click(getByRole('button', { name: /cancel/i }));
    expect(queryByText(/archiving does not delete data/i)).toBeNull();
  });

  it('no deletion language', () => {
    const { getByRole, getByText } = render(<ArchiveControl type="project" name="Test" status="active" revision={1} id="p1" />);
    fireEvent.click(getByRole('button', { name: /archive/i }));
    expect(getByText(/does not delete/i)).toBeInTheDocument();
  });
});
