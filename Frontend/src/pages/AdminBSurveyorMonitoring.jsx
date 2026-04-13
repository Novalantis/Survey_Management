import React from 'react';
import { Search, Filter, CircleArrowRight, MapPin, AlertCircle, FileText, CheckCircle2, ShieldAlert } from 'lucide-react';
import styles from './AdminBSurveyorMonitoring.module.css';

const AdminBSurveyorMonitoring = () => {
  const fleetData = [
    {
      id: "EJ",
      name: "Elena Jenkins",
      empId: "SV-4092-A",
      status: "ACTIVE",
      region: "North-West Sector",
      lastPulse: "14:22:05",
      submissions: 24
    },
    {
      id: "MR",
      name: "Marcus Rivera",
      empId: "SV-1128-B",
      status: "INACTIVE",
      region: "Downtown Grid",
      lastPulse: "11:05:41",
      submissions: 12
    },
    {
      id: "LC",
      name: "Liam Chen",
      empId: "SV-8831-C",
      status: "ACTIVE",
      region: "Central Industrial",
      lastPulse: "14:19:12",
      submissions: 31
    },
    {
      id: "SW",
      name: "Sarah Wu",
      empId: "SV-2245-A",
      status: "ALERT",
      region: "South Ridge",
      lastPulse: "13:55:00",
      submissions: 8
    }
  ];

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <div className={styles.titleArea}>
          <h1>Surveyor Monitoring</h1>
          <p>Real-time force tracking and submission auditing.</p>
        </div>
        <div className={styles.liveIndicator}>
          <span className={styles.pulseDot}></span>
          LIVE: 42 ACTIVE PERSONNEL
        </div>
      </div>

      <div className={styles.mainGrid}>
        <div className={styles.leftColumn}>
          <div className={styles.card}>
            <div className={styles.cardHeader}>
              <h2>OPERATIONAL FLEET STATUS</h2>
              <div className={styles.cardActions}>
                <Filter size={20} />
                <Search size={20} />
              </div>
            </div>
            
            <div className={styles.tableWrapper}>
              <table className={styles.fleetTable}>
                <thead>
                  <tr>
                    <th>SURVEYOR NAME</th>
                    <th>CURRENT STATUS</th>
                    <th>REGION</th>
                    <th>LAST PULSE</th>
                    <th className={styles.textRight}>SUBMISSIONS (TODAY)</th>
                  </tr>
                </thead>
                <tbody>
                  {fleetData.map((row, idx) => (
                    <tr key={idx}>
                      <td>
                        <div className={styles.surveyorInfo}>
                          <div className={styles.avatar}>{row.id}</div>
                          <div className={styles.surveyorDetails}>
                            <span className={styles.surveyorName}>{row.name}</span>
                            <span className={styles.surveyorId}>ID: {row.empId}</span>
                          </div>
                        </div>
                      </td>
                      <td>
                        <span className={`${styles.statusBadge} ${styles[row.status.toLowerCase()]}`}>
                          {row.status === 'ACTIVE' && <span className={styles.statusDotActive}></span>}
                          {row.status === 'ALERT' && <span className={styles.statusDotAlert}></span>}
                          {row.status}
                        </span>
                      </td>
                      <td>
                        <span className={styles.regionText}>{row.region}</span>
                      </td>
                      <td>{row.lastPulse}</td>
                      <td className={styles.submissionsCount}>{row.submissions.toString().padStart(2, '0')}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className={styles.kpiGrid}>
            <div className={`${styles.kpiCard} ${styles.blueCard}`}>
              <span className={styles.kpiLabel}>TOTAL SUBMISSIONS</span>
              <div className={styles.kpiValueArea}>
                <span className={styles.kpiValue}>1,402</span>
                <span className={styles.kpiTrend}>+12%</span>
              </div>
            </div>
            <div className={`${styles.kpiCard} ${styles.grayCard}`}>
              <span className={styles.kpiLabel}>FLEET EFFICIENCY</span>
              <div className={styles.kpiValueArea}>
                <span className={styles.kpiValue}>94.2%</span>
                <span className={styles.kpiStatusText}>Stable</span>
              </div>
            </div>
            <div className={`${styles.kpiCard} ${styles.whiteCard}`}>
              <span className={styles.kpiLabel}>PENDING AUDITS</span>
              <div className={styles.kpiValueArea}>
                <span className={styles.kpiValue}>18</span>
                <span className={styles.kpiAlertText}>CRITICAL</span>
              </div>
            </div>
          </div>
        </div>

        <div className={styles.rightColumn}>
          <div className={styles.logCard}>
            <div className={styles.logHeader}>
              <h2>LIVE ACTIVITY LOG</h2>
              <span className={styles.recordingDot}></span>
            </div>
            
            <div className={styles.timeline}>
              <div className={styles.timelineItem}>
                <div className={styles.timelineIcon} style={{ background: '#1e293b' }}></div>
                <div className={styles.timelineContent}>
                  <div className={styles.timelineMeta}>14:24 • ELENA JENKINS</div>
                  <div className={styles.timelineTitle}>Submission Uploaded: Parcel 882-X</div>
                  <div className={styles.timelineAttachment}>
                    <div className={styles.fileThumbnail}></div>
                    <div className={styles.fileDetails}>
                      <span className={styles.fileName}>GEODATA_LOG_V2.PDF</span>
                      <span className={styles.fileHash}>HASH: 44F9...A2B</span>
                    </div>
                  </div>
                </div>
              </div>

              <div className={styles.timelineItem}>
                <div className={styles.timelineIcon} style={{ background: '#fef08a' }}></div>
                <div className={styles.timelineContent}>
                  <div className={styles.timelineMeta}>14:18 • SYSTEM</div>
                  <div className={styles.timelineTitle}>Validation Passed: Regional Cluster #4</div>
                  <div className={styles.timelineSubtext}>Data alignment confirmed against Sovereign GIS Ledger.</div>
                </div>
              </div>

              <div className={styles.timelineItem}>
                <div className={styles.timelineIcon} style={{ background: '#ef4444' }}></div>
                <div className={styles.timelineContent}>
                  <div className={styles.timelineMeta}>13:55 • SARAH WU</div>
                  <div className={styles.timelineTitle}>Connectivity Alert: High Signal Latency</div>
                  <div className={styles.errorBadge}>ERROR_CODE: TIMEOUT_S9</div>
                </div>
              </div>

              <div className={styles.timelineItem}>
                <div className={styles.timelineIcon} style={{ background: '#94a3b8' }}></div>
                <div className={styles.timelineContent}>
                  <div className={styles.timelineMeta}>13:40 • MARCUS RIVERA</div>
                  <div className={styles.timelineTitle}>End of Shift Signal Received</div>
                  <div className={styles.timelineSubtext}>Today's total: 12 surveys. Sync completed.</div>
                </div>
              </div>
            </div>

            <button className={styles.reportBtn}>
              GENERATE FULL ACTIVITY REPORT
            </button>
          </div>
        </div>
      </div>
      
      <button className={styles.floatingActionBtn}>
        <MapPin size={24} />
      </button>
    </div>
  );
};

export default AdminBSurveyorMonitoring;
