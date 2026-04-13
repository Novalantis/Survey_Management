import React, { useState } from 'react';
import { X, CheckCircle2, AlertTriangle } from 'lucide-react';
import styles from './ApprovalModal.module.css';

const ApprovalModal = ({ 
  isOpen, 
  onClose, 
  title = "Review Submission", 
  surveyId,
  onApprove, 
  onReject 
}) => {
  const [remarks, setRemarks] = useState('');

  if (!isOpen) return null;

  return (
    <div className={styles.overlay}>
      <div className={styles.modal}>
        <div className={styles.header}>
          <div>
            <h3>{title}</h3>
            <span className={styles.subtitle}>ID: {surveyId}</span>
          </div>
          <button className={styles.closeBtn} onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        <div className={styles.content}>
          <label className={styles.label}>Review Remarks (Required for Rejection)</label>
          <textarea 
            className={styles.textarea} 
            placeholder="Type specific protocol violations or remarks here..."
            value={remarks}
            onChange={(e) => setRemarks(e.target.value)}
          ></textarea>
        </div>

        <div className={styles.footer}>
          <button 
             className={`${styles.btn} ${styles.rejectBtn}`}
             onClick={() => onReject(remarks)}
          >
             <AlertTriangle size={16} /> REJECT
          </button>
          <button 
             className={`${styles.btn} ${styles.approveBtn}`}
             onClick={() => onApprove(remarks)}
          >
             <CheckCircle2 size={16} /> APPROVE
          </button>
        </div>
      </div>
    </div>
  );
};

export default ApprovalModal;
