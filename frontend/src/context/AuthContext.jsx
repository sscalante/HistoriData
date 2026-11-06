import { createContext, useContext, useEffect, useState } from 'react';
import { supabase } from '../lib/supabase';

/**
 * @typedef {Object} User
 * @property {string} id
 * @property {string} email
 * @property {Object} user_metadata
 * @property {Object} app_metadata
 */

/**
 * @typedef {Object} Session
 * @property {User} user
 * @property {string} access_token
 * @property {string} refresh_token
 * @property {number} expires_at
 */

/**
 * @typedef {Object} AuthContextType
 * @property {User|null} user
 * @property {Session|null} session
 * @property {boolean} loading
 * @property {function(string, string): Promise<{error: Error|null}>} signIn
 * @property {function(string, string): Promise<{error: Error|null}>} signUp
 * @property {function(): Promise<void>} signOut
 * @property {function(string): Promise<{error: Error|null}>} resetPassword
 */

/** @type {import('react').Context<AuthContextType|undefined>} */
const AuthContext = createContext(undefined);

/**
 * @param {{children: import('react').ReactNode}} props
 */
export function AuthProvider({ children }) {
  /** @type {User|null} */
  const [user, setUser] = useState(null);
  /** @type {Session|null} */
  const [session, setSession] = useState(null);
  /** @type {boolean} */
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Obtener sesión inicial
    supabase.auth.getSession().then(({ data: { session } }) => {
      setSession(session);
      setUser(session?.user ?? null);
      setLoading(false);
    });

    // Escuchar cambios de autenticación
    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      setSession(session);
      setUser(session?.user ?? null);
      setLoading(false);
    });

    return () => subscription.unsubscribe();
  }, []);

  /**
   * @param {string} email
   * @param {string} password
   * @returns {Promise<{error: Error|null}>}
   */
  const signIn = async (email, password) => {
    const { error } = await supabase.auth.signInWithPassword({ email, password });
    return { error };
  };

  /**
   * @param {string} email
   * @param {string} password
   * @returns {Promise<{error: Error|null}>}
   */
  const signUp = async (email, password) => {
    const { error } = await supabase.auth.signUp({ email, password });
    return { error };
  };

  /**
   * @returns {Promise<void>}
   */
  const signOut = async () => {
    await supabase.auth.signOut();
  };

  /**
   * @param {string} email
   * @returns {Promise<{error: Error|null}>}
   */
  const resetPassword = async (email) => {
    const { error } = await supabase.auth.resetPasswordForEmail(email, {
      redirectTo: `${window.location.origin}/reset-password`,
    });
    return { error };
  };

  return (
    <AuthContext.Provider value={{ user, session, loading, signIn, signUp, signOut, resetPassword }}>
      {children}
    </AuthContext.Provider>
  );
}

/**
 * @returns {AuthContextType}
 */
export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth debe usarse dentro de AuthProvider');
  }
  return context;
}