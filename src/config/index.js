/**
 * Frontend Environment Configuration
 * Load environment variables with defaults
 */

const config = {
  // API Configuration
  API_URL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
  API_TIMEOUT: import.meta.env.VITE_API_TIMEOUT || 30000,

  // App Configuration
  APP_NAME: 'CuraPredict',
  APP_VERSION: '2.0.0',
  ENVIRONMENT: import.meta.env.MODE || 'development',

  // Feature Flags
  ENABLE_DARK_MODE: import.meta.env.VITE_ENABLE_DARK_MODE === 'true',
  ENABLE_ANALYTICS: import.meta.env.VITE_ENABLE_ANALYTICS === 'true',
  ENABLE_NOTIFICATIONS: import.meta.env.VITE_ENABLE_NOTIFICATIONS === 'true',

  // Limits
  MAX_FILE_SIZE_MB: 10,
  MAX_IMAGE_SIZE_MB: 5,
  PREDICTION_CACHE_DURATION_MS: 5 * 60 * 1000, // 5 minutes

  // Polling intervals
  PREDICTIONS_POLL_INTERVAL: 5000, // 5 seconds
  NOTIFICATIONS_POLL_INTERVAL: 10000, // 10 seconds

  // URLs
  PAGES: {
    HOME: '/',
    LOGIN: '/login',
    REGISTER: '/register',
    PREDICT: '/predict',
    PREDICT_IMAGE: '/predict-image',
    ANALYTICS: '/analytics',
    DOCTOR_DASHBOARD: '/doctor-dashboard',
    USER_DASHBOARD: '/user-dashboard',
    ADMIN_DASHBOARD: '/admin-dashboard',
    ABOUT: '/about',
    CONTACT: '/contact',
  },

  // Regex patterns
  PATTERNS: {
    EMAIL: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
    PHONE: /^[\d\s\-\+\(\)]+$/,
    URL: /^(https?:\/\/)?([\da-z\.-]+)\.([a-z\.]{2,6})([\/\w \.-]*)*\/?$/,
  },

  // Risk thresholds
  RISK_THRESHOLDS: {
    CRITICAL: 0.7,
    MODERATE: 0.4,
    ELEVATED: 0.2,
  },

  // Available roles
  USER_ROLES: {
    USER: 'User',
    DOCTOR: 'Doctor',
    ADMIN: 'Admin',
  },

  // Logging
  LOG_LEVEL: import.meta.env.VITE_LOG_LEVEL || 'info',
};

export default config;
