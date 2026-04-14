import React from 'react';
import { motion } from 'framer-motion';
import { Spinner } from './Loading';

/**
 * Enhanced Button Component
 * Supports multiple variants, sizes, and states
 */

export const Button = ({
  children,
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled = false,
  className = '',
  icon: Icon = null,
  iconPosition = 'left',
  fullWidth = false,
  type = 'button',
  onClick,
  ...props
}) => {
  // Variant styles
  const variantStyles = {
    primary:
      'bg-teal-600 hover:bg-teal-700 text-white',
    secondary:
      'bg-gray-200 hover:bg-gray-300 text-gray-800',
    danger:
      'bg-red-600 hover:bg-red-700 text-white',
    success:
      'bg-green-600 hover:bg-green-700 text-white',
    outline:
      'border-2 border-teal-600 text-teal-600 hover:bg-teal-50',
    ghost:
      'text-teal-600 hover:bg-teal-50',
  };

  // Size styles
  const sizeStyles = {
    sm: 'px-3 py-1.5 text-sm',
    md: 'px-4 py-2 text-base',
    lg: 'px-6 py-3 text-lg',
    xl: 'px-8 py-4 text-xl',
  };

  const baseStyles = `
    inline-flex items-center justify-center gap-2
    rounded-lg font-medium
    transition-all duration-200
    disabled:opacity-50 disabled:cursor-not-allowed
    focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-teal-500
  `;

  const widthClass = fullWidth ? 'w-full' : '';

  return (
    <motion.button
      type={type}
      disabled={loading || disabled}
      onClick={onClick}
      whileHover={{ scale: disabled ? 1 : 0.98 }}
      whileTap={{ scale: disabled ? 1 : 0.95 }}
      className={`
        ${baseStyles}
        ${variantStyles[variant]}
        ${sizeStyles[size]}
        ${widthClass}
        ${className}
      `}
      {...props}
    >
      {loading ? (
        <>
          <Spinner size={size === 'sm' ? 'sm' : 'md'} color="white" />
          <span>Loading...</span>
        </>
      ) : (
        <>
          {Icon && iconPosition === 'left' && <Icon className="w-5 h-5" />}
          {children}
          {Icon && iconPosition === 'right' && <Icon className="w-5 h-5" />}
        </>
      )}
    </motion.button>
  );
};

/**
 * Input Field Component
 * Standard input with validation support
 */

export const Input = React.forwardRef(
  (
    {
      label,
      error,
      required = false,
      type = 'text',
      placeholder,
      disabled = false,
      className = '',
      icon: Icon = null,
      helperText,
      ...props
    },
    ref
  ) => {
    return (
      <div className="w-full">
        {label && (
          <label className="block text-sm font-medium text-gray-700 mb-2">
            {label} {required && <span className="text-red-500">*</span>}
          </label>
        )}
        <div className="relative">
          {Icon && <Icon className="absolute left-3 top-3 w-5 h-5 text-gray-400" />}
          <input
            ref={ref}
            type={type}
            placeholder={placeholder}
            disabled={disabled}
            className={`
              w-full px-4 py-2
              border rounded-lg
              transition-colors duration-200
              focus:outline-none focus:ring-2 focus:ring-teal-500
              disabled:bg-gray-100 disabled:cursor-not-allowed
              ${Icon ? 'pl-10' : ''}
              ${error ? 'border-red-500 focus:ring-red-500' : 'border-gray-300'}
              ${className}
            `}
            {...props}
          />
        </div>
        {error && <p className="text-red-500 text-sm mt-1">{error}</p>}
        {helperText && !error && <p className="text-gray-500 text-sm mt-1">{helperText}</p>}
      </div>
    );
  }
);

Input.displayName = 'Input';

/**
 * Textarea Component
 */

export const Textarea = React.forwardRef(
  (
    {
      label,
      error,
      required = false,
      placeholder,
      disabled = false,
      rows = 4,
      className = '',
      helperText,
      ...props
    },
    ref
  ) => {
    return (
      <div className="w-full">
        {label && (
          <label className="block text-sm font-medium text-gray-700 mb-2">
            {label} {required && <span className="text-red-500">*</span>}
          </label>
        )}
        <textarea
          ref={ref}
          placeholder={placeholder}
          disabled={disabled}
          rows={rows}
          className={`
            w-full px-4 py-2
            border rounded-lg
            transition-colors duration-200
            focus:outline-none focus:ring-2 focus:ring-teal-500
            disabled:bg-gray-100 disabled:cursor-not-allowed
            ${error ? 'border-red-500 focus:ring-red-500' : 'border-gray-300'}
            ${className}
          `}
          {...props}
        />
        {error && <p className="text-red-500 text-sm mt-1">{error}</p>}
        {helperText && !error && <p className="text-gray-500 text-sm mt-1">{helperText}</p>}
      </div>
    );
  }
);

Textarea.displayName = 'Textarea';

/**
 * Select Component
 */

export const Select = React.forwardRef(
  (
    {
      label,
      error,
      required = false,
      placeholder,
      disabled = false,
      options = [],
      className = '',
      helperText,
      ...props
    },
    ref
  ) => {
    return (
      <div className="w-full">
        {label && (
          <label className="block text-sm font-medium text-gray-700 mb-2">
            {label} {required && <span className="text-red-500">*</span>}
          </label>
        )}
        <select
          ref={ref}
          disabled={disabled}
          className={`
            w-full px-4 py-2
            border rounded-lg
            transition-colors duration-200
            focus:outline-none focus:ring-2 focus:ring-teal-500
            disabled:bg-gray-100 disabled:cursor-not-allowed
            ${error ? 'border-red-500 focus:ring-red-500' : 'border-gray-300'}
            ${className}
          `}
          {...props}
        >
          {placeholder && <option value="">{placeholder}</option>}
          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        {error && <p className="text-red-500 text-sm mt-1">{error}</p>}
        {helperText && !error && <p className="text-gray-500 text-sm mt-1">{helperText}</p>}
      </div>
    );
  }
);

Select.displayName = 'Select';

/**
 * Checkbox Component
 */

export const Checkbox = React.forwardRef(
  (
    {
      label,
      error,
      disabled = false,
      className = '',
      ...props
    },
    ref
  ) => {
    return (
      <div className="flex items-center">
        <input
          ref={ref}
          type="checkbox"
          disabled={disabled}
          className={`
            w-4 h-4 rounded
            border-gray-300 border
            text-teal-600
            focus:ring-2 focus:ring-teal-500
            disabled:opacity-50 disabled:cursor-not-allowed
            ${className}
          `}
          {...props}
        />
        {label && (
          <label className="ml-3 text-sm text-gray-700">
            {label}
          </label>
        )}
        {error && <p className="text-red-500 text-sm">{error}</p>}
      </div>
    );
  }
);

Checkbox.displayName = 'Checkbox';

/**
 * Form Group Component
 * Groups multiple inputs together
 */

export const FormGroup = ({ children, className = '' }) => {
  return <div className={`space-y-4 ${className}`}>{children}</div>;
};

export default Button;
