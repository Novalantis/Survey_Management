import React, { useEffect } from 'react';
import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useError } from '../context/ErrorContext';
import { handleAuthError } from '../utils/errorHandler';

const ProtectedRoute = ({ allowedRoles }) => {
  const { isAuthenticated, user } = useAuth();
  const { showError } = useError();

  const isUnauthorized = allowedRoles && user && !allowedRoles.includes(user.role);

  useEffect(() => {
    if (!isAuthenticated) {
      showError(handleAuthError('session_expired'));
    } else if (isUnauthorized) {
      showError(handleAuthError('unauthorized'));
    }
  }, [isAuthenticated, isUnauthorized]);

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (isUnauthorized) {
    return <Navigate to="/" replace />;
  }

  return <Outlet />;
};

export default ProtectedRoute;
