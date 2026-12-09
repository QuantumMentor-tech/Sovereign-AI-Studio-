import { useCallback, useReducer } from 'react';
import { DEFAULT_ROUTE_ID, resolveRoute } from './navigation-registry.js';
import type {
  NavigationAction,
  NavigationRouteId,
  NavigationState,
} from './navigation-types.js';

// ---------------------------------------------------------------------------
// Initial state
// ---------------------------------------------------------------------------

const INITIAL_STATE: NavigationState = {
  activeRouteId: DEFAULT_ROUTE_ID,
  isSidebarExpanded: true,
  lastNavigationSource: 'initial',
};

// ---------------------------------------------------------------------------
// Reducer
// ---------------------------------------------------------------------------

function navigationReducer(
  state: NavigationState,
  action: NavigationAction
): NavigationState {
  switch (action.type) {
    case 'NAVIGATE':
      return {
        ...state,
        activeRouteId: resolveRoute(action.routeId),
        lastNavigationSource: action.source ?? 'click',
      };
    case 'COLLAPSE_SIDEBAR':
      return { ...state, isSidebarExpanded: false };
    case 'EXPAND_SIDEBAR':
      return { ...state, isSidebarExpanded: true };
    case 'TOGGLE_SIDEBAR':
      return { ...state, isSidebarExpanded: !state.isSidebarExpanded };
    case 'RESET_TO_HOME':
      return {
        ...state,
        activeRouteId: DEFAULT_ROUTE_ID,
        lastNavigationSource: 'reset',
      };
    default: {
      // exhaustive check
      const _: never = action;
      return state;
    }
  }
}

// ---------------------------------------------------------------------------
// Hook
// ---------------------------------------------------------------------------

export interface UseNavigationResult {
  readonly state: NavigationState;
  readonly navigateTo: (routeId: NavigationRouteId, source?: 'click' | 'keyboard') => void;
  readonly collapseSidebar: () => void;
  readonly expandSidebar: () => void;
  readonly toggleSidebar: () => void;
  readonly resetToHome: () => void;
}

export function useNavigation(): UseNavigationResult {
  const [state, dispatch] = useReducer(navigationReducer, INITIAL_STATE);

  const navigateTo = useCallback(
    (routeId: NavigationRouteId, source?: 'click' | 'keyboard') => {
      dispatch({
        type: 'NAVIGATE',
        routeId,
        ...(source !== undefined ? { source } : {}),
      });
    },
    []
  );

  const collapseSidebar = useCallback(() => dispatch({ type: 'COLLAPSE_SIDEBAR' }), []);
  const expandSidebar   = useCallback(() => dispatch({ type: 'EXPAND_SIDEBAR' }),   []);
  const toggleSidebar   = useCallback(() => dispatch({ type: 'TOGGLE_SIDEBAR' }),   []);
  const resetToHome     = useCallback(() => dispatch({ type: 'RESET_TO_HOME' }),    []);

  return {
    state,
    navigateTo,
    collapseSidebar,
    expandSidebar,
    toggleSidebar,
    resetToHome,
  };
}
