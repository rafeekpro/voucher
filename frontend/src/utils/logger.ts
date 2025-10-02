/**
 * Frontend logging utility with backend integration.
 *
 * Provides:
 * - Console logging for development
 * - Backend logging for production errors
 * - Correlation ID tracking
 * - Structured log format
 * - Error reporting with stack traces
 */

export enum LogLevel {
  DEBUG = 'DEBUG',
  INFO = 'INFO',
  WARNING = 'WARNING',
  ERROR = 'ERROR',
  CRITICAL = 'CRITICAL',
}

export interface LogEntry {
  timestamp: string;
  level: LogLevel;
  message: string;
  correlation_id?: string;
  metadata?: Record<string, any>;
  error?: {
    name: string;
    message: string;
    stack?: string;
  };
}

export interface LoggerConfig {
  /** Minimum log level to output */
  minLevel: LogLevel;
  /** Enable console logging */
  enableConsole: boolean;
  /** Enable backend logging */
  enableBackend: boolean;
  /** Backend logging endpoint */
  backendEndpoint: string;
  /** Environment (development, staging, production) */
  environment: string;
}

const DEFAULT_CONFIG: LoggerConfig = {
  minLevel: LogLevel.INFO,
  enableConsole: true,
  enableBackend: false,
  backendEndpoint: '/api/logs',
  environment: process.env.NODE_ENV || 'development',
};

/**
 * Logger class for frontend application.
 */
export class Logger {
  private config: LoggerConfig;
  private correlationId: string | null = null;

  constructor(config: Partial<LoggerConfig> = {}) {
    this.config = { ...DEFAULT_CONFIG, ...config };
    this.initializeCorrelationId();
  }

  /**
   * Initialize or retrieve correlation ID from session storage.
   */
  private initializeCorrelationId(): void {
    try {
      const storedId = sessionStorage.getItem('correlation_id');
      if (storedId) {
        this.correlationId = storedId;
      } else {
        this.correlationId = this.generateCorrelationId();
        sessionStorage.setItem('correlation_id', this.correlationId);
      }
    } catch (error) {
      // Fallback if sessionStorage is not available
      this.correlationId = this.generateCorrelationId();
    }
  }

  /**
   * Generate a unique correlation ID (UUID v4).
   */
  private generateCorrelationId(): string {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
      const r = (Math.random() * 16) | 0;
      const v = c === 'x' ? r : (r & 0x3) | 0x8;
      return v.toString(16);
    });
  }

  /**
   * Get current correlation ID.
   */
  getCorrelationId(): string | null {
    return this.correlationId;
  }

  /**
   * Set correlation ID (e.g., from backend response).
   */
  setCorrelationId(id: string): void {
    this.correlationId = id;
    try {
      sessionStorage.setItem('correlation_id', id);
    } catch (error) {
      // Ignore storage errors
    }
  }

  /**
   * Create a log entry structure.
   */
  private createLogEntry(
    level: LogLevel,
    message: string,
    metadata?: Record<string, any>,
    error?: Error
  ): LogEntry {
    const entry: LogEntry = {
      timestamp: new Date().toISOString(),
      level,
      message,
      correlation_id: this.correlationId || undefined,
    };

    if (metadata && Object.keys(metadata).length > 0) {
      entry.metadata = metadata;
    }

    if (error) {
      entry.error = {
        name: error.name,
        message: error.message,
        stack: error.stack,
      };
    }

    return entry;
  }

  /**
   * Check if a log level should be output based on config.
   */
  private shouldLog(level: LogLevel): boolean {
    const levels = Object.values(LogLevel);
    const levelIndex = levels.indexOf(level);
    const minLevelIndex = levels.indexOf(this.config.minLevel);
    return levelIndex >= minLevelIndex;
  }

  /**
   * Output log to console.
   */
  private logToConsole(entry: LogEntry): void {
    if (!this.config.enableConsole) return;

    const formattedMessage = `[${entry.timestamp}] ${entry.level}: ${entry.message}`;

    switch (entry.level) {
      case LogLevel.DEBUG:
        console.debug(formattedMessage, entry);
        break;
      case LogLevel.INFO:
        console.info(formattedMessage, entry);
        break;
      case LogLevel.WARNING:
        console.warn(formattedMessage, entry);
        break;
      case LogLevel.ERROR:
      case LogLevel.CRITICAL:
        console.error(formattedMessage, entry);
        break;
    }
  }

  /**
   * Send log to backend.
   */
  private async logToBackend(entry: LogEntry): Promise<void> {
    if (!this.config.enableBackend) return;

    try {
      await fetch(this.config.backendEndpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Correlation-ID': entry.correlation_id || '',
        },
        body: JSON.stringify(entry),
      });
    } catch (error) {
      // Silently fail backend logging to avoid infinite loops
      console.error('Failed to send log to backend:', error);
    }
  }

  /**
   * Log a message at the specified level.
   */
  private log(
    level: LogLevel,
    message: string,
    metadata?: Record<string, any>,
    error?: Error
  ): void {
    if (!this.shouldLog(level)) return;

    const entry = this.createLogEntry(level, message, metadata, error);

    this.logToConsole(entry);

    // Only send ERROR and CRITICAL to backend
    if (level === LogLevel.ERROR || level === LogLevel.CRITICAL) {
      this.logToBackend(entry);
    }
  }

  /**
   * Log debug message.
   */
  debug(message: string, metadata?: Record<string, any>): void {
    this.log(LogLevel.DEBUG, message, metadata);
  }

  /**
   * Log info message.
   */
  info(message: string, metadata?: Record<string, any>): void {
    this.log(LogLevel.INFO, message, metadata);
  }

  /**
   * Log warning message.
   */
  warning(message: string, metadata?: Record<string, any>): void {
    this.log(LogLevel.WARNING, message, metadata);
  }

  /**
   * Log error message.
   */
  error(message: string, error?: Error, metadata?: Record<string, any>): void {
    this.log(LogLevel.ERROR, message, metadata, error);
  }

  /**
   * Log critical error message.
   */
  critical(message: string, error?: Error, metadata?: Record<string, any>): void {
    this.log(LogLevel.CRITICAL, message, metadata, error);
  }
}

/**
 * Global logger instance.
 */
export const logger = new Logger({
  minLevel: process.env.NODE_ENV === 'production' ? LogLevel.INFO : LogLevel.DEBUG,
  enableBackend: process.env.NODE_ENV === 'production',
  environment: process.env.NODE_ENV || 'development',
});

/**
 * Setup global error handler for uncaught errors.
 */
export function setupGlobalErrorHandler(): void {
  window.addEventListener('error', (event) => {
    logger.critical('Uncaught error', event.error, {
      filename: event.filename,
      lineno: event.lineno,
      colno: event.colno,
    });
  });

  window.addEventListener('unhandledrejection', (event) => {
    logger.critical('Unhandled promise rejection', event.reason, {
      promise: String(event.promise),
    });
  });
}
