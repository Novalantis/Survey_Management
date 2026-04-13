import React, { createContext, useContext, useState, useCallback, useEffect } from 'react';
import { registerErrorListener } from '../services/api';

const ErrorContext = createContext(null);

export const ErrorProvider = ({ children }) => {
  const [errors, setErrors] = useState([]);

  const showError = useCallback((message) => {
    const id = Date.now() + Math.random();
    setErrors(prev => [...prev, { id, message }]);
    // Auto-dismiss after 4 seconds
    setTimeout(() => {
      setErrors(prev => prev.filter(e => e.id !== id));
    }, 4000);
  }, []);

  const dismissError = useCallback((id) => {
    setErrors(prev => prev.filter(e => e.id !== id));
  }, []);

  useEffect(() => {
    registerErrorListener(showError);
  }, [showError]);

  return (
    <ErrorContext.Provider value={{ errors, showError, dismissError }}>
      {children}
    </ErrorContext.Provider>
  );
};

export const useError = () => {
  const context = useContext(ErrorContext);
  if (!context) {
    throw new Error('useError must be used within an ErrorProvider');
  }
  return context;
};
