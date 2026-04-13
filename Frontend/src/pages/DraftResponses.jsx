import React from 'react';
import { Play, Trash2, Database, Lock, CalendarClock } from 'lucide-react';
import { api } from '../services/api';
import styles from './DraftResponses.module.css';

const DraftResponses = () => {
  const drafts = [
    { title: 'Regional Infrastructure Audit v2.4', ref: 'INF-8812-B', progress: 75, lastEdited: '2 hours ago' },
    { title: 'Agricultural Yield Survey - Sector 9', ref: 'AGR-0091-C', progress: 12, lastEdited: 'Yesterday, 14:30' },
    { title: 'Population Census - Micro-District B', ref: 'POP-2212-A', progress: 92, lastEdited: '3 days ago' },
    { title: 'Hydrological Safety Report', ref: 'WAT-4491-D', progress: 45, lastEdited: '5 days ago' },
  ];

  return (
    <div className={styles.container}>
      <div className={styles.pageHeader}>
        <h1 className={styles.pageTitle}>Draft Responses <span className={styles.badge}><span className={styles.dot}></span> 4 PENDING DRAFTS</span></h1>
      </div>
      
      <p className={styles.description}>
        Manage your ongoing survey field reports. Drafts are stored locally and encrypted. You must
        complete and submit these responses before the regional reporting deadline.
      </p>

      <div className={styles.tableContainer}>
        <table className={styles.table}>
          <thead>
            <tr>
              <th>SURVEY IDENTIFICATION</th>
              <th>COMPLETION STATUS</th>
              <th>LAST EDITED</th>
              <th style={{textAlign: 'right'}}>ACTIONS</th>
            </tr>
          </thead>
          <tbody>
            {drafts.map((d, i) => (
              <tr key={i}>
                <td>
                  <div className={styles.surveyTitle}>{d.title}</div>
                  <div className={styles.surveyRef}>REF: #{d.ref}</div>
                </td>
                <td>
                  <div className={styles.progressWrapper}>
                    <div className={styles.progressLabels}>
                      <span>PROGRESS</span>
                      <span>{d.progress}%</span>
                    </div>
                    <div className={styles.progressBar}>
                      <div className={styles.progressFill} style={{width: `${d.progress}%`}}></div>
                    </div>
                  </div>
                </td>
                <td className={styles.lastEdited}>
                  <div className={styles.timeWrapper}>
                    <span className={styles.clockIcon}>🕒</span> {d.lastEdited}
                  </div>
                </td>
                <td className={styles.actionsCell}>
                  <button className={styles.resumeBtn} onClick={() => api.surveys.resumeDraft(d.ref)}><Play fill="currentColor" size={12} /> Resume Survey</button>
                  <button className={styles.deleteBtn} onClick={() => api.surveys.deleteDraft(d.ref)}><Trash2 size={16} /></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className={styles.infoCards}>
        <div className={styles.infoCard}>
          <div className={styles.infoIconWrapper}><Database size={20} color="#1e2b4d" /></div>
          <div>
            <h4 className={styles.infoTitle}>Storage Management</h4>
            <p className={styles.infoDesc}>Drafts consume 12MB of local device cache. No cloud sync until submission.</p>
          </div>
        </div>
        <div className={styles.infoCard}>
          <div className={styles.infoIconWrapper}><Lock size={20} color="#1e2b4d" /></div>
          <div>
            <h4 className={styles.infoTitle}>Data Privacy</h4>
            <p className={styles.infoDesc}>All draft data is AES-256 encrypted. Access requires biometric re-auth.</p>
          </div>
        </div>
        <div className={styles.infoCard}>
          <div className={styles.infoIconWrapper}><CalendarClock size={20} color="#1e2b4d" /></div>
          <div>
            <h4 className={styles.infoTitle}>Expiry Policy</h4>
            <p className={styles.infoDesc}>Drafts older than 30 days are automatically purged from local storage.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DraftResponses;
