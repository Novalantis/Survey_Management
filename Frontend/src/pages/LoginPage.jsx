import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Eye, EyeOff, Building, ChevronDown, Headset } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useError } from '../context/ErrorContext';
import { handleValidationError, handleAuthError, handleApiError } from '../utils/errorHandler';
import styles from './LoginPage.module.css';

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const PHONE_REGEX = /^\+?[\d\s()-]{7,}$/;

const LoginPage = () => {
  const navigate = useNavigate();
  const [showPassword, setShowPassword] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const { login } = useAuth();
  const { showError } = useError();

  const handleLogin = async (e) => {
    e.preventDefault();

    const trimmedEmail = email.trim();
    // Client-side validation
    if (!trimmedEmail) {
      showError(handleValidationError('Email or Phone Number', 'required'));
      return;
    }
    if (trimmedEmail.includes('@') && !EMAIL_REGEX.test(trimmedEmail)) {
      showError(handleValidationError('Email', 'email'));
      return;
    }
    if (!trimmedEmail.includes('@') && !PHONE_REGEX.test(trimmedEmail)) {
      showError(handleValidationError('Phone Number', 'phone'));
      return;
    }
    if (!password.trim()) {
      showError(handleValidationError('Password', 'required'));
      return;
    }
    if (password.length < 6) {
      showError(handleValidationError('Password', 'min_length'));
      return;
    }

    try {
      const loggedInUser = await login({ email: trimmedEmail, password });
      const assignedRole = loggedInUser?.role;

      if (assignedRole === 'Super Admin') {
        navigate('/super-admin/dashboard');
      } else if (assignedRole === 'Admin A') {
        navigate('/admin-a/dashboard');
      } else if (assignedRole === 'Admin B') {
        navigate('/admin-b/dashboard');
      } else if (assignedRole === 'Supervisor') {
        navigate('/supervisor/dashboard');
      } else if (assignedRole === 'Surveyor') {
        navigate('/surveyor/dashboard');
      } else {
        showError(handleAuthError('invalid_credentials'));
        navigate('/login');
      }
    } catch (error) {
      showError(handleApiError(error, 'Login'));
    }
  };

  return (
    <div className={styles.container}>
      {/* Left Panel - Login */}
      <div className={styles.leftPanel}>
        <div className={styles.logoArea}>
          <h1>
            <span style={{ display:'inline-block', padding:'4px', border:'2px solid #1e2b4d', borderRadius:'4px' }}>
              <Building size={20} color="#1e2b4d" />
            </span>
            SURVEY MANAGEMENT
          </h1>
        </div>

        <h2 className={styles.formTitle}>Access Your Account</h2>

        <form onSubmit={handleLogin}>
          <div className={styles.inputGroup}>
            <label>Email or Phone Number</label>
            <div className={styles.inputWrapper}>
              <input 
                type="text" 
                className={styles.input} 
                placeholder="Enter credentials" 
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required 
              />
            </div>
          </div>

          <div className={styles.inputGroup}>
            <label>Password</label>
            <div className={styles.inputWrapper}>
              <input 
                type={showPassword ? "text" : "password"} 
                className={styles.input} 
                placeholder="••••••••" 
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required 
              />
              <span className={styles.passwordToggle} onClick={() => setShowPassword(!showPassword)}>
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </span>
            </div>
          </div>

          <div className={styles.optionsRow}>
            <label className={styles.checkboxLabel}>
              <input type="checkbox" /> Remember me
            </label>
            <a href="#" className={styles.forgotLink}>Forgot password?</a>
          </div>

          <button type="submit" className={styles.submitBtn}>
            Login to Operation
          </button>
        </form>

        <div className={styles.formFooter}>
          Authorized personnel only. Access is monitored in compliance with Survey Management institutional security protocols.
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
