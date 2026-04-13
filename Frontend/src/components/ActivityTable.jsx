import React, { useEffect, useState } from 'react';
import { api } from '../services/api';
import { useError } from '../context/ErrorContext';
import { handleApiError } from '../utils/errorHandler';
import styles from './ActivityTable.module.css';
import { Filter } from 'lucide-react';

const ActivityTable = () => {
  const [data, setData] = useState([]);
  const { showError } = useError();

  useEffect(() => {
    api.surveys.getRecent().then(setData);
  }, []);

  const getStatusClass = (status) => {
    switch (status) {
      case 'SUBMITTED': return 'status-submitted';
      case 'APPROVED': return 'status-approved';
      case 'REJECTED': return 'status-rejected';
      case 'DRAFT': return 'status-draft';
      default: return '';
    }
  };

  const getActionName = (status) => {
    if (status === 'SUBMITTED') return 'VERIFY';
    if (status === 'APPROVED') return 'VIEW';
    if (status === 'DRAFT') return 'RESUME';
    if (status === 'REJECTED') return 'REVIEW';
    return 'VIEW';
  };

  const handleRowAction = async (row) => {
    try {
      const action = getActionName(row.status);
      if (action === 'RESUME' || action === 'REVIEW') {
        await api.surveys.resumeDraft(row.id);
      } else if (action === 'VERIFY' || action === 'VIEW') {
         console.log(`[UI Handler] Opening details modal for ${row.id}`);
      }
    } catch (err) {
      // API automatically triggers ErrorAlert
    }
  };

  const handleExport = async (format) => {
    try {
      await api.reports.exportData(format);
    } catch (err) {
      // API automatically triggers ErrorAlert
    }
  };

  return (
    <div className={`card ${styles.tableContainer}`}>
      <div className={styles.header} style={{ padding: '1.5rem 1.5rem 0' }}>
        <div className={styles.titleArea}>
          <h3>SURVEY MONITORING OVERVIEW</h3>
          <p>Live feed of global survey submissions</p>
        </div>
        <div className={styles.actions}>
          <button className="btn btn-secondary" style={{ padding: '0.5rem' }} onClick={() => console.log('[UI Handler] Open global filters')}>
            <Filter size={16} />
          </button>
          <div className={styles.btnGroup}>
             <button onClick={() => handleExport('EXCEL')}>EXCEL</button>
             <button onClick={() => handleExport('CSV')}>CSV</button>
             <button onClick={() => handleExport('WORD')}>WORD</button>
          </div>
        </div>
      </div>

      <div style={{ padding: '0 1.5rem 1.5rem' }}>
        <table className={styles.table}>
          <thead>
            <tr>
              <th>SURVEY ID</th>
              <th>AGENT NAME</th>
              <th>REGION</th>
              <th>TIMESTAMP</th>
              <th>STATUS</th>
              <th>ACTION</th>
            </tr>
          </thead>
          <tbody>
            {data.map((row, idx) => (
              <tr key={idx}>
                <td><strong>{row.id}</strong></td>
                <td className={styles.agentName}>{row.agent}</td>
                <td>{row.region}</td>
                <td>{row.time}</td>
                <td>
                  <span className={`status-badge ${getStatusClass(row.status)}`}>
                    {row.status}
                  </span>
                </td>
                <td>
                  <button className={styles.actionBtn} onClick={() => handleRowAction(row)}>
                    {getActionName(row.status)}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ActivityTable;
