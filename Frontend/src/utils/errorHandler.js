/**
 * Global error handler utility for the Survey & Field Data Collection Platform.
 * Each handler returns a formatted error message string.
 * These are designed to work with the ErrorContext's showError() method.
 */

/**
 * Handle API request failures. 
 * Call this in catch blocks of any api.* call.
 */
export const handleApiError = (error, context = '') => {
  const prefix = context ? `${context}: ` : '';
  if (error?.response?.status === 401) {
    return `${prefix}Session expired. Please re-authenticate.`;
  }
  if (error?.response?.status === 403) {
    return `${prefix}Unauthorized access attempt detected.`;
  }
  if (error?.response?.status === 404) {
    return `${prefix}Requested resource not found.`;
  }
  if (error?.response?.status >= 500) {
    return `${prefix}Server error. Please try again later.`;
  }
  if (error?.message) {
    return `${prefix}${error.message}`;
  }
  return `${prefix}An unexpected error occurred. Please retry.`;
};

/**
 * Handle form validation errors.
 * Accepts field name + validation type for consistent messaging.
 */
export const handleValidationError = (field, type = 'required') => {
  const messages = {
    required: `${field} is required and cannot be empty.`,
    email: `${field} must be a valid email address (e.g., user@org.gov).`,
    phone: `${field} must be a valid phone number format.`,
    password_mismatch: `Passwords do not match. Please re-enter.`,
    min_length: `${field} is too short. Minimum 6 characters required.`,
  };
  return messages[type] || `${field} contains an invalid value.`;
};

/**
 * Handle authentication-specific errors.
 */
export const handleAuthError = (type = 'generic') => {
  const messages = {
    invalid_credentials: 'Invalid email or password. Please check your credentials.',
    unauthorized: 'You do not have permission to access this resource.',
    session_expired: 'Your session has expired. Please log in again.',
    account_locked: 'This account has been deactivated. Contact your administrator.',
    generic: 'Authentication failed. Please try again.',
  };
  return messages[type] || messages.generic;
};
