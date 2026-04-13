import React, { useState, useEffect } from 'react';
import DashboardCards from '../components/DashboardCards';
import ActivityTable from '../components/ActivityTable';
import { api } from '../services/api';
import { Share2, CheckCircle2 } from 'lucide-react';

const AdminBDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      await api.surveys.getOverview('Admin B');
      setStats({
        totalSurveys: '312', 
        activeAgents: '8',
        healthScore: '100%',
        pendingOps: '15'
      });
      setLoading(false);
    };
    fetchData();
  }, []);

  if (loading) return <div style={{padding:'2rem'}}>Syncing Operational Data...</div>;

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '2rem' }}>
      
      {/* Left Column */}
      <div style={{ flex: '1 1 min(100%, 600px)', minWidth: 0, display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)' }}>Sector Allotment & Analytics</h2>
        <DashboardCards stats={stats} />
        
        {/* Survey Allotment Status Cards */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem' }}>
           <div className="card" style={{ padding: '1.5rem', borderLeft: '4px solid #10b981' }}>
              <div style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '700' }}>COMPLETED</div>
              <div style={{ fontSize: '2rem', fontWeight: '700' }}>240</div>
           </div>
           <div className="card" style={{ padding: '1.5rem', borderLeft: '4px solid #f59e0b' }}>
              <div style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '700' }}>IN PROGRESS</div>
              <div style={{ fontSize: '2rem', fontWeight: '700' }}>56</div>
           </div>
           <div className="card" style={{ padding: '1.5rem', borderLeft: '4px solid #ef4444' }}>
              <div style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '700' }}>REJECTED</div>
              <div style={{ fontSize: '2rem', fontWeight: '700' }}>16</div>
           </div>
        </div>

        <h3 style={{ fontSize: '1rem', fontWeight: '700', color: 'var(--text-primary)' }}>Submission Monitoring Preview</h3>
        <ActivityTable />
      </div>

      {/* Right Column */}
      <div style={{ flex: '1 1 300px', display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <div className="card" style={{ padding: '1.5rem', backgroundColor: 'var(--bg-sidebar)', color: 'white' }}>
           <h3 style={{ fontSize: '0.875rem', fontWeight: '700', marginBottom: '1.5rem' }}>APPROVAL WORKFLOW</h3>
           <button onClick={() => api.actions.batchApprove(['batch-admin-b-surveys'])} style={{ width: '100%', padding: '0.75rem', backgroundColor: '#10b981', color: 'white', border: 'none', borderRadius: '4px', fontWeight: '600', marginBottom: '1rem', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
             <CheckCircle2 size={16} /> Batch Approve (12)
           </button>
           <button onClick={() => api.reports.exportData('PDF', { sector: 'Admin B' })} style={{ width: '100%', padding: '0.75rem', backgroundColor: 'transparent', border: '1px solid rgba(255,255,255,0.2)', color: 'white', borderRadius: '4px', fontWeight: '600', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
             <Share2 size={16} /> Export Sector Audit
           </button>
        </div>

        <div className="card" style={{ padding: '1.5rem' }}>
          <h3 style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '1rem', fontWeight: '700' }}>REJECTION REMARKS HISTORY</h3>
          <div style={{ padding: '1rem', backgroundColor: '#fef2f2', border: '1px solid #fecaca', borderRadius: '6px', marginBottom: '0.5rem' }}>
            <span style={{ fontSize: '0.65rem', fontWeight: '700', color: '#b91c1c' }}>SURVEY #090-B</span>
            <p style={{ fontSize: '0.875rem', color: '#7f1d1d', margin: '0.25rem 0 0 0' }}>Missing boundary coordinate photos.</p>
          </div>
          <div style={{ padding: '1rem', backgroundColor: '#fef2f2', border: '1px solid #fecaca', borderRadius: '6px' }}>
            <span style={{ fontSize: '0.65rem', fontWeight: '700', color: '#b91c1c' }}>SURVEY #082-A</span>
            <p style={{ fontSize: '0.875rem', color: '#7f1d1d', margin: '0.25rem 0 0 0' }}>Invalid signature mismatch.</p>
          </div>
        </div>
      </div>
      
    </div>
  );
};

export default AdminBDashboard;
