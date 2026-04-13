import React from 'react';
import { 
  Download, 
  FileText, 
  File as FileIcon, 
  Printer, 
  TrendingUp,
  ArrowUpRight,
  Filter,
  MoreVertical
} from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, Tooltip, Cell, ReferenceLine } from 'recharts';
import styles from './AdminReports.module.css';

const chartData = [
  { month: 'JAN', value: 300 },
  { month: 'FEB', value: 400 },
  { month: 'MAR', value: 550 },
  { month: 'APR', value: 480 },
  { month: 'MAY', value: 600 },
  { month: 'JUN', value: 1240, active: true },
];

const auditLogs = [
  {
    time: "2023-10-24\n14:22:10",
    initials: "JD",
    name: "John Doe",
    action: "Bulk Survey Allocation: Batch-782",
    sector: "Urban North",
    securityLevel: "L3 AUTHORIZED",
    status: "approved"
  },
  {
    time: "2023-10-24\n13:05:44",
    initials: "SM",
    name: "Sarah Miller",
    action: "Report Export (CSV Format)",
    sector: "Global Ops",
    securityLevel: "L2 AUTHORIZED",
    status: "submitted"
  },
  {
    time: "2023-10-24\n11:15:02",
    initials: "AA",
    name: "Admin A",
    action: "System Overhaul Parameter Adj.",
    sector: "Command Central",
    securityLevel: "ROOT ACCESS",
    status: "approved",
    isRoot: true,
  },
  {
    time: "2023-10-24\n09:44:12",
    initials: "RB",
    name: "Robert Brown",
    action: "GIS Map Marker Addition",
    sector: "South Highland",
    securityLevel: "L1 AUTHORIZED",
    status: "draft"
  }
];

const AdminReports = () => {
  return (
    <div className={styles.page}>
      <div>
        <div className={styles.breadcrumb}>OPERATIONS › REGIONAL REPORTS</div>
        <div className={styles.headerRow}>
          <h1 className={styles.pageTitle}>Regional Analytics Hub</h1>
          <div className={styles.actions}>
            <button className={styles.actionBtn}>
              <Download size={14} /> CSV
            </button>
            <button className={styles.actionBtn}>
              <FileIcon size={14} /> EXCEL
            </button>
            <button className={styles.actionBtn}>
              <FileText size={14} /> WORD
            </button>
            <button className={styles.primaryBtn}>
              <Printer size={16} /> Generate PDF
            </button>
          </div>
        </div>
      </div>

      <div className={styles.summaryCards}>
        {/* Card 1 */}
        <div className={styles.card}>
          <div className={styles.cardSubtitle}>ACTIVE SURVEY NODES</div>
          <div className={styles.cardValue}>1,482</div>
          <div className={styles.greenText}>
            <TrendingUp size={14} /> +12.4% vs last month
          </div>
          {/* Decorative graphic would go here */}
        </div>

        {/* Card 2 */}
        <div className={styles.card}>
          <div className={styles.cardSubtitle}>COMPLETION RATE</div>
          <div className={styles.headerRow}>
             <div className={styles.cardValue}>94.2%</div>
             <div style={{width: '100px'}}>
                <div className={styles.distBar} style={{height: '12px'}}>
                  <div className={styles.distFill} style={{width: '94%', backgroundColor: '#0f172a'}}></div>
                </div>
             </div>
          </div>
          <p className={styles.progressText}>
            Exceeding national benchmark by <strong>3.1%</strong> across 12 sectors.
          </p>
        </div>

        {/* Card 3 */}
        <div className={styles.card} style={{backgroundColor: '#0f172a', color: 'white'}}>
          <div className={styles.cardSubtitle} style={{color: '#94a3b8'}}>OPERATIONAL HEALTH</div>
          <div className={styles.cardValue} style={{color: 'white', fontSize: '1.5rem'}}>Optimal Command</div>
          
          <div className={styles.headerRow} style={{marginTop: '1.5rem'}}>
             <div style={{display: 'flex'}}>
                <div className={styles.userAvatar} style={{border: '2px solid #0f172a', marginLeft: 0}}>JD</div>
                <div className={styles.userAvatar} style={{border: '2px solid #0f172a', marginLeft: '-10px', backgroundColor: '#3b82f6'}}>SM</div>
                <div className={styles.userAvatar} style={{border: '2px solid #0f172a', marginLeft: '-10px', backgroundColor: '#eab308'}}>AA</div>
                <div className={styles.userAvatar} style={{border: '2px solid #0f172a', marginLeft: '-10px', backgroundColor: '#1e293b', fontSize: '10px'}}>+18</div>
             </div>
             <div style={{backgroundColor: '#064e3b', color: '#10b981', padding: '0.25rem 0.5rem', borderRadius: '4px', fontSize: '0.65rem', fontWeight: '700', border: '1px solid #047857'}}>
                STATUS: NOMINAL
             </div>
          </div>
        </div>
      </div>

      <div className={styles.mainGrid}>
        
        {/* Left Col - Chart */}
        <div className={styles.chartCard} style={{backgroundColor: '#f8fafc', padding: 0}}>
           <div style={{padding: '1.5rem 1.5rem 0 1.5rem'}}>
             <div className={styles.chartHeader}>
               <h2 className={styles.chartTitle}>Survey Completion Trends</h2>
               <button className={styles.timeFilter}>Last 6 Months</button>
             </div>
           </div>
           
           <div style={{height: '300px', width: '100%', marginTop: 'auto'}}>
             <ResponsiveContainer width="100%" height="100%">
               <BarChart data={chartData} margin={{ top: 0, right: 30, left: 30, bottom: 20 }}>
                 <XAxis dataKey="month" axisLine={false} tickLine={false} tick={{fill: '#94a3b8', fontSize: 10, fontWeight: 700}} dy={10} />
                 <Tooltip cursor={{fill: 'transparent'}} />
                 <Bar dataKey="value" radius={[4, 4, 0, 0]} maxBarSize={40}>
                   {chartData.map((entry, index) => (
                     <Cell key={`cell-${index}`} fill={entry.active ? '#0f172a' : '#e2e8f0'} />
                   ))}
                 </Bar>
               </BarChart>
             </ResponsiveContainer>
           </div>
        </div>

        {/* Right Col - Distribution */}
        <div className={styles.sideCard} style={{backgroundColor: '#f8fafc'}}>
          <h3 className={styles.sideCardTitle}>REGIONAL DISTRIBUTION</h3>
          
          <div className={styles.distributionList}>
            <div className={styles.distItem}>
               <div className={styles.distHeader}>
                 <span className={styles.distLabel}>Northern Sector</span>
                 <span className={styles.distValue}>342 Units</span>
               </div>
               <div className={styles.distBar}>
                 <div className={styles.distFill} style={{width: '75%', backgroundColor: '#1e3a8a'}}></div>
               </div>
            </div>

            <div className={styles.distItem}>
               <div className={styles.distHeader}>
                 <span className={styles.distLabel}>Coastal Region</span>
                 <span className={styles.distValue}>288 Units</span>
               </div>
               <div className={styles.distBar}>
                 <div className={styles.distFill} style={{width: '60%', backgroundColor: '#1e3a8a'}}></div>
               </div>
            </div>

            <div className={styles.distItem}>
               <div className={styles.distHeader}>
                 <span className={styles.distLabel}>Highland Territory</span>
                 <span className={styles.distValue}>195 Units</span>
               </div>
               <div className={styles.distBar}>
                 <div className={styles.distFill} style={{width: '40%', backgroundColor: '#93c5fd'}}></div>
               </div>
            </div>
          </div>

          <button className={styles.viewMapLink}>
             View Detailed Map <ArrowUpRight size={16} />
          </button>
        </div>

      </div>

      <div className={styles.tableSection}>
        <div className={styles.tableHeader}>
          <h2 className={styles.tableTitle}>Regional Audit Log</h2>
          <div className={styles.tableActions}>
            <button className={styles.tableActionBtn}><Filter size={16} /></button>
            <button className={styles.tableActionBtn}><MoreVertical size={16} /></button>
          </div>
        </div>

        <table>
          <thead>
            <tr>
              <th style={{width: '120px'}}>TIMESTAMP</th>
              <th>ADMINISTRATOR</th>
              <th>ACTION EVENT</th>
              <th>SECTOR</th>
              <th>SECURITY LEVEL</th>
              <th>STATUS</th>
            </tr>
          </thead>
          <tbody>
            {auditLogs.map((log, index) => (
              <tr key={index}>
                <td className={styles.timestamp}>
                  {log.time.split('\n').map((line, i) => (
                    <div key={i}>{line}</div>
                  ))}
                </td>
                <td>
                  <div className={styles.userCell}>
                     <div className={styles.userAvatar} style={{backgroundColor: log.name === 'Admin A' ? '#0f172a' : '#94a3b8'}}>{log.initials}</div>
                     {log.name}
                  </div>
                </td>
                <td className={styles.actionCell}>{log.action}</td>
                <td style={{fontWeight: 600}}>{log.sector}</td>
                <td>
                  <span className={`${styles.securityLevel} ${log.isRoot ? styles.root : ''}`}>
                    {log.securityLevel}
                  </span>
                </td>
                <td>
                  <span className={`${styles.statusPill} ${styles[log.status]}`}>{log.status}</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        <div className={styles.tableFooter}>
          <span>SHOWING 1-15 OF 248 ENTRIES</span>
          <div className={styles.pagination}>
            <button className={styles.pageBtn}>Previous</button>
            <button className={styles.pageBtn}>Next</button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminReports;
