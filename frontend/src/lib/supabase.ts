import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY;

export const supabase = createClient(supabaseUrl, supabaseAnonKey, {
  auth: {
    autoRefreshToken: true,
    persistSession: true,
    detectSessionInUrl: true,
  },
});

// Tipos para TypeScript (si usas TS) o documentación para JSDoc
/**
 * @typedef {Object} User
 * @property {string} id - UUID del usuario
 * @property {string} email - Email del usuario
 * @property {Object} user_metadata - Metadatos del usuario
 * @property {Object} app_metadata - Metadatos de la app
 */

/**
 * @typedef {Object} Session
 * @property {User} user - Usuario autenticado
 * @property {string} access_token - Token de acceso (JWT)
 * @property {string} refresh_token - Token de refresco
 * @property {number} expires_at - Timestamp de expiración
 */

export type User = {
  id: string;
  email: string;
  user_metadata: Record<string, any>;
  app_metadata: Record<string, any>;
};

export type Session = {
  user: User;
  access_token: string;
  refresh_token: string;
  expires_at: number;
};