import React from 'react';
import { BrowserRouter as Router } from 'react-router-dom';
import AppRoutes from './routes/AppRoutes';
import { AuthProvider } from './context/AuthContext';
import { ErrorProvider } from './context/ErrorContext';
import ErrorAlert from './components/ErrorAlert';
import './App.css';

function App() {
  return (
    <ErrorProvider>
      <AuthProvider>
        <Router>
          <div className="app">
            <ErrorAlert />
            <AppRoutes />
          </div>
        </Router>
      </AuthProvider>
    </ErrorProvider>
  );
}

export default App;
