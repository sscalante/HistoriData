import { createContext, useContext, useReducer, useCallback } from 'react';

const initialState = {
  documentos: [],
  selectedDoc: null,
  processing: false,
  result: null,
};

function reducer(state, action) {
  switch (action.type) {
    case 'SET_DOCS':
      return { ...state, documentos: action.payload };
    case 'SELECT_DOC':
      return { ...state, selectedDoc: action.payload, result: null };
    case 'SET_PROCESSING':
      return { ...state, processing: action.payload };
    case 'SET_RESULT':
      return { ...state, result: action.payload, processing: false };
    case 'ADD_DOC':
      return { ...state, documentos: [action.payload, ...state.documentos] };
    default:
      return state;
  }
}

const DocumentContext = createContext(null);

export function DocumentProvider({ children }) {
  const [state, dispatch] = useReducer(reducer, initialState);
  const setDocs = useCallback((d) => dispatch({ type: 'SET_DOCS', payload: d }), []);
  const selectDoc = useCallback((d) => dispatch({ type: 'SELECT_DOC', payload: d }), []);
  const setProcessing = useCallback((v) => dispatch({ type: 'SET_PROCESSING', payload: v }), []);
  const setResult = useCallback((r) => dispatch({ type: 'SET_RESULT', payload: r }), []);
  const addDoc = useCallback((d) => dispatch({ type: 'ADD_DOC', payload: d }), []);
  return (
    <DocumentContext.Provider value={{ state, setDocs, selectDoc, setProcessing, setResult, addDoc }}>
      {children}
    </DocumentContext.Provider>
  );
}

export function useDocs() {
  const ctx = useContext(DocumentContext);
  if (!ctx) throw new Error('useDocs must be inside DocumentProvider');
  return ctx;
}
