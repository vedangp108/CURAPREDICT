/**
 * Frontend utilities for CuraPredict
 * Common functions for API calls, error handling, data formatting, etc.
 */

// ═════════════════════════════════════════════════════════════════
// API CLIENT
// ═════════════════════════════════════════════════════════════════

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default apiClient;

// ═════════════════════════════════════════════════════════════════
// ERROR HANDLING
// ═════════════════════════════════════════════════════════════════

export const getErrorMessage = (error) => {
  if (error.response?.data?.error) {
    return error.response.data.error;
  }
  if (error.response?.data?.detail) {
    return error.response.data.detail;
  }
  if (error.message) {
    return error.message;
  }
  return 'An unexpected error occurred. Please try again.';
};

export const getFieldErrors = (error) => {
  if (error.response?.data?.errors) {
    return error.response.data.errors;
  }
  if (error.response?.data) {
    return error.response.data;
  }
  return {};
};

// ═════════════════════════════════════════════════════════════════
// DATA FORMATTING
// ═════════════════════════════════════════════════════════════════

export const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
};

export const formatCurrency = (value) => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(value);
};

export const formatPercentage = (value) => {
  return `${(value * 100).toFixed(2)}%`;
};

export const formatProbability = (value) => {
  return `${(value * 100).toFixed(1)}%`;
};

export const getRiskColor = (probability) => {
  if (probability >= 0.7) return '#dc2626';  // Red
  if (probability >= 0.4) return '#f59e0b';  // Amber
  if (probability >= 0.2) return '#eab308';  // Yellow
  return '#22c55e';  // Green
};

export const getRiskText = (probability) => {
  if (probability >= 0.7) return 'Critical Risk';
  if (probability >= 0.4) return 'Moderate Risk';
  if (probability >= 0.2) return 'Elevated Risk';
  return 'Low Risk';
};

// ═════════════════════════════════════════════════════════════════
// FORM VALIDATION
// ═════════════════════════════════════════════════════════════════

export const validateEmail = (email) => {
  const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return regex.test(email);
};

export const validatePassword = (password) => {
  if (password.length < 12) {
    return 'Password must be at least 12 characters long';
  }
  if (!/[a-z]/.test(password)) {
    return 'Password must contain lowercase letters';
  }
  if (!/[A-Z]/.test(password)) {
    return 'Password must contain uppercase letters';
  }
  if (!/[0-9]/.test(password)) {
    return 'Password must contain numbers';
  }
  if (!/[!@#$%^&*]/.test(password)) {
    return 'Password must contain special characters (!@#$%^&*)';
  }
  return null;
};

export const validatePhone = (phone) => {
  const regex = /^[\d\s\-\+\(\)]+$/;
  return regex.test(phone) && phone.length >= 10;
};

// ═════════════════════════════════════════════════════════════════
// FILE HANDLING
// ═════════════════════════════════════════════════════════════════

export const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
};

export const isValidFileType = (file, allowedTypes) => {
  return allowedTypes.includes(file.type);
};

export const isValidFileSize = (file, maxSizeMB) => {
  return file.size <= maxSizeMB * 1024 * 1024;
};

// ═════════════════════════════════════════════════════════════════
// LOCAL STORAGE HELPERS
// ═════════════════════════════════════════════════════════════════

export const storage = {
  set: (key, value) => {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
      console.error('Error saving to localStorage:', error);
    }
  },
  get: (key) => {
    try {
      const item = localStorage.getItem(key);
      return item ? JSON.parse(item) : null;
    } catch (error) {
      console.error('Error reading from localStorage:', error);
      return null;
    }
  },
  remove: (key) => {
    try {
      localStorage.removeItem(key);
    } catch (error) {
      console.error('Error removing from localStorage:', error);
    }
  },
  clear: () => {
    try {
      localStorage.clear();
    } catch (error) {
      console.error('Error clearing localStorage:', error);
    }
  },
};

// ═════════════════════════════════════════════════════════════════
// DEBOUNCE & THROTTLE
// ═════════════════════════════════════════════════════════════════

export const debounce = (func, delay) => {
  let timeoutId;
  return (...args) => {
    clearTimeout(timeoutId);
    timeoutId = setTimeout(() => func(...args), delay);
  };
};

export const throttle = (func, limit) => {
  let inThrottle;
  return (...args) => {
    if (!inThrottle) {
      func(...args);
      inThrottle = true;
      setTimeout(() => (inThrottle = false), limit);
    }
  };
};

// ═════════════════════════════════════════════════════════════════
// TOAST NOTIFICATIONS (Context will use this)
// ═════════════════════════════════════════════════════════════════

let toastCallbacks = [];

export const onToastChange = (callback) => {
  toastCallbacks.push(callback);
  return () => {
    toastCallbacks = toastCallbacks.filter((cb) => cb !== callback);
  };
};

export const showToast = (title, message, type = 'info', duration = 3000) => {
  const id = Date.now();
  const toast = { id, title, message, type };
  toastCallbacks.forEach((cb) => cb(toast));
  
  if (duration > 0) {
    setTimeout(() => {
      toastCallbacks.forEach((cb) => cb({ ...toast, remove: id }));
    }, duration);
  }
  
  return id;
};

export const hideToast = (id) => {
  toastCallbacks.forEach((cb) => cb({ remove: id }));
};
