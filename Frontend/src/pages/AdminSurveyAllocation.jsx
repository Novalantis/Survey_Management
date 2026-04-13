import React from 'react';
import { 
  Download, 
  CheckSquare, 
  MapPin, 
  AlignLeft, 
  Building2, 
  Trash2,
  MoreVertical,
  Filter
} from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, Tooltip, Cell } from 'recharts';
import styles from './AdminSurveyAllocation.module.css';

const sectorData = [
  { name: 'A', agri: 400, infra: 0 },
  { name: 'B', agri: 500, infra: 0 },
  { name: 'C', agri: 200, infra: 0 },
  { name: 'D', agri: 600, infra: 0 },
  { name: 'E', agri: 400, infra: 0 },
];

const tableData = [
  {
    id: '#SVY-2024-001',
    type: 'Infrastructure Audit',
    region: 'Northern Territory',
    group: 'Group Alpha-9',
    date: 'Oct 24, 2024',
    time: '14:22 PM',
    status: 'approved',
    iconType: 'building'
  },
  {
    id: '#SVY-2024-002',
    type: 'Population Consensus',
    region: 'Southern District',
    group: 'Civil Services Team',
    date: 'Oct 25, 2024',
    time: '09:15 AM',
    status: 'submitted',
    iconType: 'map'
  },
  {
    id: '#SVY-2024-003',
    type: 'Agricultural Yield',
    region: 'Central Valley',
    group: 'Agri-Metrics Div',
    date: 'Oct 26, 2024',
    time: 'Pending',
    status: 'draft',
    iconType: 'align'
  },
  {
    id: '#SVY-2024-004',
    type: 'Waste Management',
    region: 'Coastal Sector',
    group: 'Public Works B',
    date: 'Oct 26, 2024',
    time: '16:40 PM',
    status: 'rejected',
    iconType: 'trash'
  }
];

const getIcon = (type) => {
  switch(type) {
    case 'building': return <Building2 size={16} />;
    case 'map': return <MapPin size={16} />;
    case 'align': return <AlignLeft size={16} />;
    case 'trash': return <Trash2 size={16} />;
    default: return <MapPin size={16} />;
  }
};

const AdminSurveyAllocation = () => {
  return (
    <div className={styles.page}>
      
      <div className={styles.headerRow}>
        <div className={styles.titleContainer}>
          <h1 className={styles.pageTitle}>Survey Allocation Overview</h1>
          <p className={styles.pageSubtitle}>
            Manage deployment, assign administrative regions, and monitor survey lifecycle.
          </p>
        </div>
        
        <div className={styles.actions}>
          <button className={styles.secondaryBtn}>
            <Download size={18} /> Export Ledger
          </button>
          <button className={styles.primaryBtn}>
            <CheckSquare size={18} /> New Allocation
          </button>
        </div>
      </div>

      <div className={styles.mainGrid}>
        
        {/* Left Col - Card */}
        <div className={styles.card}>
          <div className={styles.cardHeader}>
             <div>
               <h2 className={styles.cardTitle}>Sector Distribution</h2>
               <div className={styles.cardSubtitle}>LIVE OPERATION DENSITY</div>
             </div>
             
             <div className={styles.legend}>
                <div className={styles.legendItem}>
                  <div className={styles.legendDot} style={{backgroundColor: '#1e3a8a'}}></div> AGRI
                </div>
                <div className={styles.legendItem} style={{backgroundColor: '#ffedd5', color: '#c2410c'}}>
                  <div className={styles.legendDot} style={{backgroundColor: '#c2410c'}}></div> INFRA
                </div>
             </div>
          </div>

          <div className={styles.chartContainer}>
            <ResponsiveContainer width="100%" height="100%">
               <BarChart data={sectorData}>
                 <Bar dataKey="agri" fill="#0f172a" radius={[2, 2, 0, 0]} barSize={60} />
               </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Right Col - Status */}
        <div className={styles.statusCard}>
          <div>
            <h2 className={styles.statusTitle}>Status Summary</h2>
            <div className={styles.statusSubtitle}>ACTIVE CYCLE METRICS</div>
          </div>

          <div style={{marginTop: 'auto'}}>
            <div className={styles.totalSection}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
                 <div className={styles.totalLabel}>Total Allocations</div>
                 <div className={styles.totalValue}>1,284</div>
              </div>
            </div>

            <div className={styles.progressBar}>
              <div className={styles.progressFill} style={{width: '80%'}}></div>
            </div>

            <div className={styles.metricsGrid}>
              <div className={styles.metricBox}>
                <div className={styles.metricLabel}>SUCCESS RATE</div>
                <div className={styles.metricValue}>98.2%</div>
              </div>
              <div className={styles.metricBox}>
                <div className={styles.metricLabel}>PENDING</div>
                <div className={styles.metricValue}>142</div>
              </div>
            </div>
          </div>
        </div>

      </div>

      <div className={styles.tableSection}>
        <div className={styles.filters}>
          <div className={styles.filterGroup}>
             <div className={styles.filterItem}>
               <span className={styles.filterLabel}>REGION</span>
               <select className={styles.selectBox}>
                  <option>All Jurisdictions</option>
               </select>
             </div>
             <div className={styles.filterItem}>
               <span className={styles.filterLabel}>GROUP</span>
               <select className={styles.selectBox}>
                  <option>Operational All</option>
               </select>
             </div>
          </div>
          
          <div className={styles.advancedFilters}>
             <button className={styles.advancedBtn}>
               <Filter size={16} /> Advanced Filters
             </button>
             <button className={styles.clearBtn}>Clear</button>
          </div>
        </div>

        <table>
          <thead>
            <tr>
              <th>SURVEY ID</th>
              <th>REGION / GROUP</th>
              <th>ALLOCATION DATE</th>
              <th>COMPLIANCE STATUS</th>
              <th style={{textAlign: 'right', paddingRight: '1rem'}}>ACTION</th>
            </tr>
          </thead>
          <tbody>
            {tableData.map((row, idx) => (
              <tr key={idx}>
                <td>
                  <div className={styles.surveyIdTitle}>{row.id}</div>
                  <div className={styles.surveyIdSub}>{row.type}</div>
                </td>
                <td>
                  <div className={styles.regionGroup}>
                     <div className={`${styles.regionIcon} ${row.status === 'rejected' ? styles.red : row.status === 'draft' ? styles.gray : ''}`}>
                       {getIcon(row.iconType)}
                     </div>
                     <div>
                       <div className={styles.dateTitle}>{row.region}</div>
                       <div className={styles.surveyIdSub}>{row.group}</div>
                     </div>
                  </div>
                </td>
                <td>
                   <div className={styles.dateTitle}>{row.date}</div>
                   <div className={styles.surveyIdSub}>{row.time}</div>
                </td>
                <td>
                   <span className={`${styles.statusPill} ${styles[row.status]}`}>
                     {row.status}
                   </span>
                </td>
                <td className={styles.actionCell}>
                  <button className={styles.moreBtn}>
                     <MoreVertical size={20} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        <div className={styles.tableFooter}>
           <span>SHOWING 1-4 OF 128 OPERATIONS</span>
           <div className={styles.pagination}>
             <button className={styles.pageBtn}>‹</button>
             <button className={`${styles.pageBtn} ${styles.active}`}>1</button>
             <button className={styles.pageBtn}>2</button>
             <button className={styles.pageBtn}>3</button>
             <button className={styles.pageBtn}>›</button>
           </div>
        </div>
      </div>
      
    </div>
  );
};

export default AdminSurveyAllocation;
