/**
 * Frontend Configuration
 *
 * Provides type-safe configuration using Vite environment variables.
 * All configuration is loaded from .env files based on the environment.
 *
 * @see https://vitejs.dev/guide/env-and-mode.html
 */

export interface Config {
  /** Backend API base URL */
  apiUrl: string;

  /** Current environment */
  environment: 'development' | 'staging' | 'production';

  /** Google OAuth Client ID */
  googleClientId: string;

  /** Stripe Publishable Key (public, safe for client-side) */
  stripePublicKey: string;

  /** Enable debug logging */
  debug: boolean;

  /** Application version */
  appVersion: string;
}

/**
 * Validate that required configuration is present
 * @throws Error if required config is missing
 */
function validateConfig(config: Config): void {
  const errors: string[] = [];

  if (!config.apiUrl) {
    errors.push('VITE_API_URL is required');
  }

  if (config.environment === 'production') {
    if (!config.googleClientId) {
      errors.push('VITE_GOOGLE_CLIENT_ID is required in production');
    }
    if (!config.stripePublicKey) {
      errors.push('VITE_STRIPE_PUBLIC_KEY is required in production');
    }
  }

  if (errors.length > 0) {
    throw new Error(
      `Configuration validation failed:\n${errors.map(e => `  - ${e}`).join('\n')}`
    );
  }
}

/**
 * Load and validate configuration from environment variables
 */
function loadConfig(): Config {
  const config: Config = {
    apiUrl: import.meta.env.VITE_API_URL || 'http://localhost:8000',
    environment:
      (import.meta.env.VITE_ENVIRONMENT as Config['environment']) || 'development',
    googleClientId: import.meta.env.VITE_GOOGLE_CLIENT_ID || '',
    stripePublicKey: import.meta.env.VITE_STRIPE_PUBLIC_KEY || '',
    debug: import.meta.env.VITE_DEBUG === 'true' || import.meta.env.DEV,
    appVersion: import.meta.env.VITE_APP_VERSION || '1.0.0',
  };

  // Validate configuration
  validateConfig(config);

  // Log configuration in development (excluding sensitive values)
  if (config.debug) {
    console.log('Configuration loaded:', {
      ...config,
      googleClientId: config.googleClientId ? '[PRESENT]' : '[MISSING]',
      stripePublicKey: config.stripePublicKey ? '[PRESENT]' : '[MISSING]',
    });
  }

  return config;
}

/**
 * Singleton configuration instance
 */
const config: Config = loadConfig();

export default config;

/**
 * Type-safe access to import.meta.env
 * This helps TypeScript understand the environment variables
 */
interface ImportMetaEnv {
  readonly VITE_API_URL: string;
  readonly VITE_ENVIRONMENT: string;
  readonly VITE_GOOGLE_CLIENT_ID: string;
  readonly VITE_STRIPE_PUBLIC_KEY: string;
  readonly VITE_DEBUG: string;
  readonly VITE_APP_VERSION: string;
  readonly DEV: boolean;
  readonly PROD: boolean;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
