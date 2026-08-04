/**
 * Local inline SVG navigation icons.
 * All icons use currentColor for fill/stroke.
 * All icons share a 24×24 viewBox and 1.5 stroke-width.
 * No external icon dependency.
 */

import type { ReactElement, SVGProps } from 'react';

type IconProps = Omit<SVGProps<SVGSVGElement>, 'viewBox' | 'xmlns'>;

function Icon({ children, 'aria-hidden': ariaHidden = true, ...props }: IconProps & { children: ReactElement | ReactElement[] }): ReactElement {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      width="20"
      height="20"
      aria-hidden={ariaHidden}
      focusable="false"
      {...props}
    >
      {children}
    </svg>
  );
}

export function HomeIcon(props: IconProps): ReactElement {
  return <Icon {...props}><path d="M3 9.5L12 3l9 6.5V21a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9.5z" /><path d="M9 22V12h6v10" /></Icon>;
}

export function WorkspacesIcon(props: IconProps): ReactElement {
  return <Icon {...props}><rect x="3" y="3" width="8" height="8" rx="1" /><rect x="13" y="3" width="8" height="8" rx="1" /><rect x="3" y="13" width="8" height="8" rx="1" /><rect x="13" y="13" width="8" height="8" rx="1" /></Icon>;
}

export function AgentsIcon(props: IconProps): ReactElement {
  return <Icon {...props}><circle cx="12" cy="8" r="4" /><path d="M6 20v-1a6 6 0 0 1 12 0v1" /><path d="M18 14l2 2-2 2" /><path d="M6 14l-2 2 2 2" /></Icon>;
}

export function ModelsIcon(props: IconProps): ReactElement {
  return <Icon {...props}><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" /><polyline points="3.27 6.96 12 12.01 20.73 6.96" /><line x1="12" y1="22.08" x2="12" y2="12" /></Icon>;
}

export function KnowledgeIcon(props: IconProps): ReactElement {
  return <Icon {...props}><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" /><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" /></Icon>;
}

export function ToolsIcon(props: IconProps): ReactElement {
  return <Icon {...props}><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z" /></Icon>;
}

export function ModelLabIcon(props: IconProps): ReactElement {
  return <Icon {...props}><path d="M9 3H5a2 2 0 0 0-2 2v4m6-6h10a2 2 0 0 1 2 2v4M9 3v18m0 0h10a2 2 0 0 0 2-2v-4M9 21H5a2 2 0 0 1-2-2v-4m0 0h18" /></Icon>;
}

export function ActivityIcon(props: IconProps): ReactElement {
  return <Icon {...props}><polyline points="22 12 18 12 15 21 9 3 6 12 2 12" /></Icon>;
}

export function SettingsIcon(props: IconProps): ReactElement {
  return <Icon {...props}><circle cx="12" cy="12" r="3" /><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" /></Icon>;
}

export function CollapseIcon(props: IconProps): ReactElement {
  return <Icon {...props}><path d="M11 17l-5-5 5-5" /><path d="M18 17l-5-5 5-5" /></Icon>;
}

export function ExpandIcon(props: IconProps): ReactElement {
  return <Icon {...props}><path d="M13 17l5-5-5-5" /><path d="M6 17l5-5-5-5" /></Icon>;
}

export function WorkspaceOfflineIcon(props: IconProps): ReactElement {
  return <Icon {...props}><circle cx="12" cy="12" r="3" /><line x1="3" y1="3" x2="21" y2="21" /><path d="M10.68 10.68a2 2 0 0 0 2.64 2.64" /><path d="M6.09 6.09A7 7 0 0 0 12 19a7 7 0 0 0 4.95-2.05" /><path d="M12 5a7 7 0 0 1 7 7" /></Icon>;
}
