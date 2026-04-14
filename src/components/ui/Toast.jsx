import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

/**
 * Toast Notification Component
 * Modern, animated toast system for user feedback
 */

const Toast = ({ id, title, message, type = 'info', onRemove }) => {
  useEffect(() => {
    const timer = setTimeout(() => {
      onRemove(id);
    }, 4000);
    return () => clearTimeout(timer);
  }, [id, onRemove]);

  const getColors = () => {
    switch (type) {
      case 'success':
        return {
          bg: 'bg-green-50',
          border: 'border-green-200',
          icon: '✓',
          iconColor: 'text-green-600',
          textColor: 'text-green-900',
          titleColor: 'text-green-800 font-semibold',
        };
      case 'error':
        return {
          bg: 'bg-red-50',
          border: 'border-red-200',
          icon: '✕',
          iconColor: 'text-red-600',
          textColor: 'text-red-900',
          titleColor: 'text-red-800 font-semibold',
        };
      case 'warning':
        return {
          bg: 'bg-yellow-50',
          border: 'border-yellow-200',
          icon: '⚠',
          iconColor: 'text-yellow-600',
          textColor: 'text-yellow-900',
          titleColor: 'text-yellow-800 font-semibold',
        };
      default:
        return {
          bg: 'bg-blue-50',
          border: 'border-blue-200',
          icon: 'ℹ',
          iconColor: 'text-blue-600',
          textColor: 'text-blue-900',
          titleColor: 'text-blue-800 font-semibold',
        };
    }
  };

  const colors = getColors();

  return (
    <motion.div
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className={`${colors.bg} border ${colors.border} rounded-lg p-4 shadow-lg backdrop-blur-sm`}
    >
      <div className="flex gap-3">
        <span className={`flex-shrink-0 text-lg ${colors.iconColor}`}>{colors.icon}</span>
        <div className="flex-grow">
          {title && <p className={colors.titleColor}>{title}</p>}
          <p className={`text-sm ${colors.textColor}`}>{message}</p>
        </div>
        <button
          onClick={() => onRemove(id)}
          className={`flex-shrink-0 ${colors.textColor} hover:opacity-70`}
        >
          ✕
        </button>
      </div>
    </motion.div>
  );
};

export const ToastContainer = ({ toasts, onRemove }) => {
  return (
    <div className="fixed top-4 right-4 z-50 w-96 space-y-2">
      <AnimatePresence>
        {toasts.map((toast) => (
          <Toast
            key={toast.id}
            id={toast.id}
            title={toast.title}
            message={toast.message}
            type={toast.type}
            onRemove={onRemove}
          />
        ))}
      </AnimatePresence>
    </div>
  );
};

export default Toast;
