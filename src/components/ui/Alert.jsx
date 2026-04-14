import React from 'react';
import { motion } from 'framer-motion';

/**
 * Alert Component
 * Supports different types and dismissible alerts
 */

export const Alert = ({
  type = 'info',
  title = '',
  message,
  onDismiss = null,
  icon: Icon = null,
  className = '',
}) => {
  const alertStyles = {
    info: {
      container: 'bg-blue-50 border border-blue-200',
      title: 'text-blue-800 font-semibold',
      text: 'text-blue-700',
      icon: 'text-blue-600',
    },
    success: {
      container: 'bg-green-50 border border-green-200',
      title: 'text-green-800 font-semibold',
      text: 'text-green-700',
      icon: 'text-green-600',
    },
    warning: {
      container: 'bg-yellow-50 border border-yellow-200',
      title: 'text-yellow-800 font-semibold',
      text: 'text-yellow-700',
      icon: 'text-yellow-600',
    },
    error: {
      container: 'bg-red-50 border border-red-200',
      title: 'text-red-800 font-semibold',
      text: 'text-red-700',
      icon: 'text-red-600',
    },
  };

  const style = alertStyles[type];

  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      className={`${style.container} rounded-lg p-4 flex gap-3 ${className}`}
    >
      {Icon && <Icon className={`w-5 h-5 flex-shrink-0 ${style.icon}`} />}
      <div className="flex-grow">
        {title && <p className={`text-sm ${style.title}`}>{title}</p>}
        <p className={`text-sm ${style.text}`}>{message}</p>
      </div>
      {onDismiss && (
        <button
          onClick={onDismiss}
          className={`flex-shrink-0 ${style.text} hover:opacity-70 transition-opacity`}
        >
          ✕
        </button>
      )}
    </motion.div>
  );
};

/**
 * Inline Error Alert
 */

export const ErrorAlert = ({ error, onDismiss }) => {
  if (!error) return null;
  return (
    <Alert
      type="error"
      title="Error"
      message={typeof error === 'string' ? error : error.message || 'An error occurred'}
      onDismiss={onDismiss}
    />
  );
};

/**
 * Inline Success Alert
 */

export const SuccessAlert = ({ message, onDismiss }) => {
  if (!message) return null;
  return (
    <Alert
      type="success"
      title="Success"
      message={message}
      onDismiss={onDismiss}
    />
  );
};

export default Alert;
