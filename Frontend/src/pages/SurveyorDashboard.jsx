import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { MapPin, CheckCircle2, AlertCircle, RefreshCw, FileText, ChevronRight, Plus, FolderOpen } from 'lucide-react';
import { api } from '../services/api';
import styles from './SurveyorDashboard.module.css';

const SurveyorDashboard = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState({ totalAssigned: '0', inProgress: '0', submitted: '0', approved: '0', rejected: '0' });
  const [loading, setLoading] = useState(true);
  const [surveys, setSurveys] = useState([]);
  const [activities, setActivities] = useState([]);

  useEffect(() => {
    const fetchSurveyorData = async () => {
      setLoading(true);
      try {
        const dashboardStats = await api.surveys.getOverview('Surveyor');
        setStats(dashboardStats);
        const fetchedSurveys = await api.assignments.getAssigned();
        setSurveys(Array.isArray(fetchedSurveys) ? fetchedSurveys : []);
        // Set empty activities for MVP since it relates to an audit trail endpoint which might not perfectly match 'activities'
        setActivities([]);
      } catch (e) {
        console.error("Dashboard fetch error:", e);
      } finally {
        setLoading(false);
      }
    };
    fetchSurveyorData();
  }, []);

  const cards = [
    { title: 'TOTAL ASSIGNED', value: stats.totalAssigned || 0, borderColor: '#1e2b4d' },
    { title: 'IN PROGRESS', value: stats.inProgress || 0, borderColor: '#60a5fa' },
    { title: 'SUBMITTED', value: stats.submitted || 0, borderColor: '#cbd5e1' },
    { title: 'APPROVED', value: stats.approved || 0, borderColor: '#f59e0b' },
    { title: 'REJECTED', value: stats.rejected || 0, borderColor: '#ef4444', actionRequired: true },
  ];

  if (loading) return <div style={{padding:'2rem'}}>Syncing backend data...</div>;

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <div>
          <h1 className={styles.greeting}>Welcome, Marcus</h1>
          <p className={styles.subtitle}>You have <strong>12</strong> assigned surveys remaining for this period.</p>
        </div>
        <div className={styles.headerActions}>
          <button className={styles.primaryBtn} onClick={() => { api.surveys.startNew(); navigate('/surveyor/fill-survey'); }}><Plus size={16} /> Start New Survey</button>
          <button className={styles.secondaryBtn} onClick={() => navigate('/surveyor/draft-responses')}><FolderOpen size={16} /> Continue Draft</button>
        </div>
      </div>

      <div className={styles.cardsGrid}>
        {cards.map((c, i) => (
          <div key={i} className={styles.statCard} style={{ borderLeft: `4px solid ${c.borderColor}`, backgroundColor: c.actionRequired ? '#fef2f2' : '#ffffff' }}>
            <span className={styles.cardTitle} style={{ color: c.actionRequired ? '#b91c1c' : '#64748b' }}>{c.title}</span>
            <div className={styles.cardValue} style={{ color: c.actionRequired ? '#b91c1c' : '#0f172a' }}>{c.value}</div>
            {c.actionRequired && <div className={styles.actionRequired}><AlertCircle size={12} /> Action Required</div>}
          </div>
        ))}
      </div>

      <div className={styles.mainLayout}>
        <div className={styles.leftColumn}>
          <div className={styles.sectionHeader}>
            <h2>Assigned Surveys</h2>
            <a href="#" className={styles.viewAll}>View All <ChevronRight size={16} /></a>
          </div>

          <table className={styles.table}>
            <thead>
              <tr>
                <th>SURVEY TITLE</th>
                <th>STATUS</th>
                <th>DUE DATE</th>
                <th>LAST UPDATED</th>
                <th>ACTION</th>
              </tr>
            </thead>
            <tbody>
              {surveys.map((s, i) => (
                <tr key={i}>
                  <td>
                    <div className={styles.surveyTitle}>{s.title}</div>
                    <div className={styles.district}>District: {s.district}</div>
                  </td>
                  <td>
                    <span className={`${styles.badge} ${styles[s.status.toLowerCase()]}`}>{s.status}</span>
                  </td>
                  <td className={styles.date}>{s.dueDate}</td>
                  <td className={styles.date} style={{fontStyle: 'italic'}}>{s.lastUpdated}</td>
                  <td>
                    <a href="#" className={`${styles.actionLink} ${s.action === 'Correct' ? styles.actionRed : ''}`} onClick={(e) => { e.preventDefault(); if(s.action === 'Edit') api.surveys.resumeDraft(s.title); else console.log(`[UI Handler] ${s.action}: ${s.title}`); }}>{s.action}</a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          <div className={styles.progressSection}>
            <h3 className={styles.progressTitle}>ACTIVE SUBMISSION PROGRESS</h3>
            <div className={styles.progressItem}>
               <div className={styles.progressHeader}>
                  <span>Agriculture Census #402</span>
                  <span>82%</span>
               </div>
               <div className={styles.progressBar}><div className={styles.progressFill} style={{width: '82%'}}></div></div>
            </div>
            <div className={styles.progressItem}>
               <div className={styles.progressHeader}>
                  <span>Land Tenure Audit-V3 (Revision)</span>
                  <span>45%</span>
               </div>
               <div className={styles.progressBar}><div className={styles.progressFill} style={{width: '45%'}}></div></div>
            </div>
          </div>
        </div>

        <div className={styles.rightColumn}>
          <h2 className={styles.sectionHeading}>Recent Activity</h2>
          <div className={styles.activityTimeline}>
            {activities.map((a, i) => (
              <div key={i} className={styles.activityItem}>
                <div className={styles.activityIconWrapper}>
                   {a.type === 'approved' && <CheckCircle2 size={16} color="#f59e0b" />}
                   {a.type === 'rejected' && <AlertCircle size={16} color="#ef4444" />}
                   {a.type === 'sync' && <RefreshCw size={16} color="#3b82f6" />}
                   {a.type === 'draft' && <FileText size={16} color="#64748b" />}
                </div>
                <div className={`${styles.activityContent} ${a.type === 'rejected' ? styles.rejectedAlert : ''}`}>
                   {a.type === 'rejected' && <a href="#" className={styles.viewComments}>VIEW COMMENTS</a>}
                   <h4>{a.title}</h4>
                   <p>{a.desc}</p>
                   <span className={styles.time}>{a.time}</span>
                </div>
              </div>
            ))}
            <button className={styles.loadMoreBtn} onClick={() => console.log('[UI Handler] Load full activity log')}>LOAD FULL ACTIVITY LOG <div className={styles.loadMoreIcon}><Plus size={16}/></div></button>
          </div>

          <div className={styles.mapCard}>
             <div className={styles.mapMock}>
               <div className={styles.mapMarker}><MapPin size={20} color="white" /></div>
             </div>
             <div className={styles.mapInfo}>
               <div className={styles.mapCardTitle}>CURRENT ASSIGNMENT ZONE</div>
               <div className={styles.mapCardZone}>Piedmont Region - District 12</div>
               <div className={styles.mapTags}>
                 <span className={styles.mapTag}>GPS ACTIVE</span>
                 <span className={styles.mapTag}>5G CONNECTED</span>
               </div>
             </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SurveyorDashboard;
