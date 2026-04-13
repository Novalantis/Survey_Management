import React from 'react';
import { AlertTriangle, X } from 'lucide-react';
import { useError } from '../context/ErrorContext';
import styles from './ErrorAlert.module.css';

const ErrorAlert = () => {
  const { errors, dismissError } = useError();

  if (errors.length === 0) return null;

  return (
    <div className={styles.container}>
      {errors.map((error) => (
        <div key={error.id} className={styles.alert}>
          <div className={styles.iconWrapper}>
            <AlertTriangle size={18} color="white" />
          </div>
          <div className={styles.content}>
            <span className={styles.title}>Error</span>
            <span className={styles.message}>{error.message}</span>
          </div>
          <button className={styles.closeBtn} onClick={() => dismissError(error.id)}>
            <X size={16} />
          </button>
          <div className={styles.progressBar}>
            <div className={styles.progressFill} />
          </div>
        </div>
      ))}
    </div>
  );
};

export default ErrorAlert;
