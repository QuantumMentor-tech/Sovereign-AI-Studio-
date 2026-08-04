import {
  createContext,
  useContext,
  useId,
  useState,
  useRef,
  type KeyboardEvent,
  type ReactElement,
  type ReactNode,
} from 'react';
import { cn } from '../utils/class-names.js';

interface TabItem {
  readonly id: string;
  readonly label: string;
  readonly disabled?: boolean;
  readonly content: ReactNode;
}

interface TabsContextValue {
  readonly activeId: string;
  readonly baseId: string;
  readonly onChange: (id: string) => void;
}

const TabsContext = createContext<TabsContextValue | null>(null);

interface TabsProps {
  readonly items: readonly TabItem[];
  readonly defaultActiveId?: string;
  readonly activeId?: string;
  readonly onChange?: (id: string) => void;
  readonly className?: string;
}

export function Tabs({
  items,
  defaultActiveId,
  activeId: controlledId,
  onChange: controlledChange,
  className,
}: TabsProps): ReactElement {
  const baseId = useId();
  const firstEnabled = items.find((t) => !t.disabled)?.id ?? (items[0]?.id ?? '');
  const [internalId, setInternalId] = useState(defaultActiveId ?? firstEnabled);

  const activeId = controlledId ?? internalId;
  const onChange = (id: string): void => {
    setInternalId(id);
    controlledChange?.(id);
  };

  const enabledIds = items.filter((t) => !t.disabled).map((t) => t.id);

  function handleKeyDown(e: KeyboardEvent<HTMLButtonElement>, currentId: string): void {
    const currentIndex = enabledIds.indexOf(currentId);
    let nextId: string | undefined;

    if (e.key === 'ArrowRight') {
      nextId = enabledIds[(currentIndex + 1) % enabledIds.length];
    } else if (e.key === 'ArrowLeft') {
      nextId = enabledIds[(currentIndex - 1 + enabledIds.length) % enabledIds.length];
    } else if (e.key === 'Home') {
      nextId = enabledIds[0];
    } else if (e.key === 'End') {
      nextId = enabledIds[enabledIds.length - 1];
    }

    if (nextId !== undefined) {
      e.preventDefault();
      onChange(nextId);
      // Move focus to the newly selected tab
      const tabEl = document.getElementById(`${baseId}-tab-${nextId}`);
      tabEl?.focus();
    }
  }

  const activeItem = items.find((t) => t.id === activeId);

  return (
    <TabsContext.Provider value={{ activeId, baseId, onChange }}>
      <div className={cn('sov-tabs', className)}>
        <div role="tablist" className="sov-tabs__list" aria-orientation="horizontal">
          {items.map((item) => {
            const isActive = item.id === activeId;
            return (
              <button
                key={item.id}
                id={`${baseId}-tab-${item.id}`}
                role="tab"
                aria-selected={isActive}
                aria-controls={`${baseId}-panel-${item.id}`}
                tabIndex={isActive ? 0 : -1}
                disabled={item.disabled}
                className={cn('sov-tabs__tab', isActive && 'sov-tabs__tab--active')}
                onClick={() => !item.disabled && onChange(item.id)}
                onKeyDown={(e) => handleKeyDown(e, item.id)}
              >
                {item.label}
              </button>
            );
          })}
        </div>

        {items.map((item) => (
          <div
            key={item.id}
            id={`${baseId}-panel-${item.id}`}
            role="tabpanel"
            aria-labelledby={`${baseId}-tab-${item.id}`}
            hidden={item.id !== activeId}
            className="sov-tabs__panel"
          >
            {item.id === activeId && item.content}
          </div>
        ))}
      </div>
    </TabsContext.Provider>
  );
}
