import { createContext, useContext, useReducer, useCallback } from 'react';

const initialState = {
  entities: [],
  selectedEntity: null,
  analytics: null,
  loading: false,
  error: null,
  feedbackStats: null,
};

function reducer(state, action) {
  switch (action.type) {
    case 'SET_LOADING':
      return { ...state, loading: true, error: null };
    case 'SET_ERROR':
      return { ...state, loading: false, error: action.payload };
    case 'SET_ENTITIES':
      return { ...state, entities: action.payload, loading: false };
    case 'SET_SELECTED':
      return { ...state, selectedEntity: action.payload };
    case 'SET_ANALYTICS':
      return { ...state, analytics: action.payload, loading: false };
    case 'SET_FEEDBACK_STATS':
      return { ...state, feedbackStats: action.payload };
    case 'CLEAR_ERROR':
      return { ...state, error: null };
    default:
      return state;
  }
}

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [state, dispatch] = useReducer(reducer, initialState);

  const setLoading = useCallback(() => dispatch({ type: 'SET_LOADING' }), []);
  const setError = useCallback((err) => dispatch({ type: 'SET_ERROR', payload: err }), []);
  const setEntities = useCallback((data) => dispatch({ type: 'SET_ENTITIES', payload: data }), []);
  const setSelected = useCallback((e) => dispatch({ type: 'SET_SELECTED', payload: e }), []);
  const setAnalytics = useCallback((data) => dispatch({ type: 'SET_ANALYTICS', payload: data }), []);
  const setFeedbackStats = useCallback((data) => dispatch({ type: 'SET_FEEDBACK_STATS', payload: data }), []);
  const clearError = useCallback(() => dispatch({ type: 'CLEAR_ERROR' }), []);

  return (
    <AppContext.Provider value={{ state, setLoading, setError, setEntities, setSelected, setAnalytics, setFeedbackStats, clearError }}>
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be inside AppProvider');
  return ctx;
}
