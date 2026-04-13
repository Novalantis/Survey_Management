import React from 'react';
import { 
  Filter,
} from 'lucide-react';
import styles from './AdminBSurveyAllotment.module.css';

const surveyData = [
  {
    id: '#SV-2024-001',
    name: 'Topographical Audit Phase II',
    subtitle: 'INSTITUTIONAL MAPPING',
    region: 'North District',
    surveyorAvatar: 'MA',
    surveyorImg: 'https://ui-avatars.com/api/?name=Marcus+Aurelius&background=0f172a&color=fff',
    surveyorName: 'Marcus Aurelius',
    progressVal: 85,
    progressText: '120/140 Units'
  },
  {
    id: '#SV-2024-002',
    name: 'Wetland Boundary Delimitation',
    subtitle: 'ENVIRONMENTAL PROTOCOL',
    region: 'Eastern Corridor',
    surveyorAvatar: 'ER',
    surveyorImg: 'https://ui-avatars.com/api/?name=Elena+Rodriguez&background=0f172a&color=fff',
    surveyorName: 'Elena Rodriguez',
    progressVal: 42,
    progressText: '54/128 Units'
  },
  {
    id: '#SV-2024-003',
    name: 'Subterranean Utility Mapping',
    subtitle: 'INFRASTRUCTURE LEDGER',
    region: 'Central Valley',
    surveyorAvatar: 'SC',
    surveyorImg: 'https://ui-avatars.com/api/?name=Samuel+Chen&background=facc15&color=0f172a',
    surveyorName: 'Samuel Chen',
    progressVal: 100,
    progressText: '210/210 Units'
  },
  {
    id: '#SV-2024-004',
    name: 'Agricultural Zonal Validation',
    subtitle: 'RURAL CENSUS',
    region: 'Southern Coastal',
    surveyorAvatar: 'JD',
    surveyorImg: 'https://ui-avatars.com/api/?name=Jane+Doe&background=e2e8f0&color=0f172a',
    surveyorName: 'Jane Doe',
    progressVal: 12,
    progressText: '45/380 Units'
  }
];

const AdminBSurveyAllotment = () => {
  return (
    <div className={styles.page}>
      
      {/* Header Section */}
      <div className={styles.headerRow}>
        <div className={styles.titleContainer}>
          <h1 className={styles.pageTitle}>Assigned Surveys</h1>
          <p className={styles.pageDescription}>
            Oversee active field operations, monitor progression metrics, and validate surveyor compliance across regional jurisdictions.
          </p>
        </div>
        
        <div className={styles.summaryStats}>
          <div className={styles.summaryCard}>
            <div className={styles.summaryIconBox} style={{ backgroundColor: '#e0e7ff' }}>
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="9" stroke="#cbd5e1" strokeWidth="3" strokeDasharray="14 42" strokeLinecap="round" transform="rotate(-90 12 12)"/>
                    <circle cx="12" cy="12" r="9" stroke="#94a3b8" strokeWidth="3" strokeDasharray="42 14" strokeLinecap="round" transform="rotate(-90 12 12)"/>
                </svg>
            </div>
            <div>
              <div className={styles.summaryLabel}>AVG COMPLETION</div>
              <div className={styles.summaryValue}>74.2%</div>
            </div>
          </div>
          
          <div className={styles.summaryCard}>
            <div className={styles.summaryIconBox} style={{ backgroundColor: '#ffedd5' }}>
               <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#0f172a" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="8" y1="6" x2="21" y2="6"></line><line x1="8" y1="12" x2="21" y2="12"></line><line x1="8" y1="18" x2="21" y2="18"></line><line x1="3" y1="6" x2="3.01" y2="6"></line><line x1="3" y1="12" x2="3.01" y2="12"></line><line x1="3" y1="18" x2="3.01" y2="18"></line></svg>
            </div>
            <div>
              <div className={styles.summaryLabel}>TOTAL UNITS</div>
              <div className={styles.summaryValue}>1,284</div>
            </div>
          </div>
        </div>
      </div>

      <div className={styles.contentLayout}>
        {/* Filters Sidebar */}
        <div className={styles.filterSidebar}>
          <div className={styles.filterHeader}>
             <span style={{ fontWeight: '800', fontSize: '0.875rem', color: '#0f172a', letterSpacing: '0.5px' }}>FILTERS</span>
             <Filter size={18} color="#64748b" />
          </div>

          <div className={styles.filterGroup}>
             <label className={styles.filterLabel}>SURVEY NAME</label>
             <input type="text" className={styles.filterInput} placeholder="Filter by ID or Name" />
          </div>

          <div className={styles.filterGroup}>
             <label className={styles.filterLabel}>REGION</label>
             <select className={styles.filterSelect}>
               <option>All Regions</option>
             </select>
          </div>

          <div className={styles.filterGroup}>
             <label className={styles.filterLabel}>SURVEYOR</label>
             <select className={styles.filterSelect}>
               <option>All Surveyors</option>
             </select>
          </div>

          <div className={styles.filterGroup}>
             <label className={styles.filterLabel}>PRIORITY</label>
             <div className={styles.priorityToggleGroup}>
                <button className={styles.priorityToggleBtnActive}>High</button>
                <button className={styles.priorityToggleBtn}>Medium</button>
                <button className={styles.priorityToggleBtn}>Low</button>
             </div>
          </div>

          <button className={styles.applyBtn}>Apply Protocols</button>
        </div>

        {/* Data List */}
        <div className={styles.dataArea}>
           <div className={styles.tableCard}>
              <table className={styles.dataTable}>
                <thead>
                  <tr>
                    <th>SURVEY ID</th>
                    <th>SURVEY NAME</th>
                    <th>REGION</th>
                    <th>LEAD SURVEYOR</th>
                    <th style={{ width: '180px' }}>PROGRESS</th>
                  </tr>
                </thead>
                <tbody>
                  {surveyData.map((row, idx) => (
                    <tr key={idx}>
                      <td className={styles.tableId}>
                         <div style={{ fontWeight: '800', color: '#0f172a', fontSize: '0.75rem', letterSpacing: '0.5px' }}>
                           {row.id.split('-').map((part, i, arr) => (
                              <React.Fragment key={i}>
                                {part}{i !== arr.length - 1 && '-'}
                                {i !== arr.length - 1 && <br/>}
                              </React.Fragment>
                           ))}
                         </div>
                      </td>
                      <td>
                        <div className={styles.tableName}>{row.name}</div>
                        <div className={styles.tableSubtitle}>{row.subtitle}</div>
                      </td>
                      <td className={styles.tableRegion}>{row.region}</td>
                      <td>
                        <div className={styles.surveyorBlock}>
                          <img src={row.surveyorImg} alt="avatar" className={styles.surveyorAvatar} />
                          <span className={styles.surveyorName}>{row.surveyorName}</span>
                        </div>
                      </td>
                      <td>
                        <div className={styles.progressCell}>
                          <div className={styles.progressHeader}>
                             <span className={styles.progressPercent}>{row.progressVal}%</span>
                             <span className={styles.progressText}>{row.progressText}</span>
                          </div>
                          <div className={styles.progressBarBg}>
                             <div 
                               className={styles.progressBarFill} 
                               style={{ 
                                 width: `${row.progressVal}%`,
                                 backgroundColor: row.progressVal === 100 ? '#fcd34d' : row.progressVal > 50 ? '#0f172a' : row.progressVal > 20 ? '#1e3a8a' : '#ef4444' 
                               }} 
                             />
                          </div>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              <div className={styles.paginationArea}>
                 <div className={styles.pagInfo}>SHOWING 4 OF 28 RECORDS</div>
                 <div className={styles.pagControls}>
                   <button className={styles.pagBtn}>‹</button>
                   <button className={`${styles.pagBtn} ${styles.pagActive}`}>1</button>
                   <button className={styles.pagBtn}>2</button>
                   <button className={styles.pagBtn}>3</button>
                   <button className={styles.pagBtn}>›</button>
                 </div>
              </div>
           </div>
        </div>
      </div>
    </div>
  );
};

export default AdminBSurveyAllotment;
