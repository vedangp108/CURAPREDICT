import React, { createContext, useContext, useState, useCallback } from 'react';
import { ToastContainer } from '../components/ui/Toast';

/**
 * Toast Context
 * Provides toast notification functionality globally
 */

const ToastContext = createContext();

export const ToastProvider = ({ children }) => {
  const [toasts, setToasts] = useState([]);

  const addToast = useCallback((title, message, type = 'info', duration = 3000) => {
    const id = Date.now() + Math.random();
    const toast = { id, title, message, type };

    setToasts((prev) => [...prev, toast]);

    if (duration > 0) {
      setTimeout(() => {
        removeToast(id);
      }, duration);
    }

    return id;
  }, []);

  const removeToast = useCallback((id) => {
    setToasts((prev) => prev.filter((toast) => toast.id !== id));
  }, []);

  const showSuccess = useCallback(
    (message, title = 'Success') => {
      return addToast(title, message, 'success', 3000);
    },
    [addToast]
  );

  const showError = useCallback(
    (message, title = 'Error') => {
      return addToast(title, message, 'error', 4000);
    },
    [addToast]
  );

  const showWarning = useCallback(
    (message, title = 'Warning') => {
      return addToast(title, message, 'warning', 4000);
    },
    [addToast]
  );

  const showInfo = useCallback(
    (message, title = 'Info') => {
      return addToast(title, message, 'info', 3000);
    },
    [addToast]
  );

  const value = {
    addToast,
    removeToast,
    showSuccess,
    showError,
    showWarning,
    showInfo,
    toasts,
  };

  return (
    <ToastContext.Provider value={value}>
      {children}
      <ToastContainer
        toasts={toasts}
        onRemove={removeToast}
      />
    </ToastContext.Provider>
  );
};

/**
 * Hook to use toast notifications
 */

export const useToast = () => {
  const context = useContext(ToastContext);
  if (!context) {
    throw new Error('useToast must be used within ToastProvider');
  }
  return context;
};

export default ToastContext;
