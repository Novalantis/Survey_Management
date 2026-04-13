import React, { useState, useEffect } from 'react';
import DashboardCards from '../components/DashboardCards';
import ActivityTable from '../components/ActivityTable';
import MapPreview from '../components/MapPreview';
import { api } from '../services/api';
import { CheckCircle2, AlertTriangle, ShieldCheck } from 'lucide-react';

const SupervisorDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      await api.surveys.getOverview('Supervisor');
      setStats({
        totalSurveys: '144', 
        activeAgents: '12',
        healthScore: '96.2%',
        pendingOps: '22'
      });
      setLoading(false);
    };
    fetchData();
  }, []);

  if (loading) return <div style={{padding:'2rem'}}>Syncing Team Data...</div>;

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '2rem' }}>
      
      {/* Left Column */}
      <div style={{ flex: '1 1 min(100%, 600px)', minWidth: 0, display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)' }}>Team Assigned Surveys Summary</h2>
        <DashboardCards stats={stats} />
        
        {/* Submission Validation Queue */}
        <div className="card" style={{ padding: '1.5rem', backgroundColor: '#fefce8', border: '1px solid #fef08a' }}>
           <h3 style={{ fontSize: '0.875rem', fontWeight: '700', color: '#854d0e', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <AlertTriangle size={16} /> VALIDATION QUEUE (3 PENDING)
           </h3>
           <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', backgroundColor: 'white', padding: '1rem', borderRadius: '6px', marginBottom: '0.5rem' }}>
             <div>
               <div style={{ fontSize: '0.875rem', fontWeight: '700', color: '#0f172a' }}>Sector 9 Audit</div>
               <div style={{ fontSize: '0.75rem', color: '#64748b' }}>Submitted by Elena Jenkins</div>
             </div>
             <button onClick={() => api.actions.approve('sector-9-audit', 'Reviewed by supervisor')} style={{ padding: '0.5rem 1rem', backgroundColor: '#1e293b', color: 'white', border: 'none', borderRadius: '4px', fontSize: '0.75rem', fontWeight: '600', cursor: 'pointer' }}>Review</button>
           </div>
           <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', backgroundColor: 'white', padding: '1rem', borderRadius: '6px' }}>
             <div>
               <div style={{ fontSize: '0.875rem', fontWeight: '700', color: '#0f172a' }}>City Infrastructure Phase 1</div>
               <div style={{ fontSize: '0.75rem', color: '#64748b' }}>Submitted by Liam Chen</div>
             </div>
             <button onClick={() => api.actions.approve('city-infra-phase-1', 'Reviewed by supervisor')} style={{ padding: '0.5rem 1rem', backgroundColor: '#1e293b', color: 'white', border: 'none', borderRadius: '4px', fontSize: '0.75rem', fontWeight: '600', cursor: 'pointer' }}>Review</button>
           </div>
        </div>

        <h3 style={{ fontSize: '1rem', fontWeight: '700', color: 'var(--text-primary)' }}>Surveyor Activity Preview</h3>
        <ActivityTable />
      </div>

      {/* Right Column */}
      <div style={{ flex: '1 1 320px', display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        
        <div className="card" style={{ padding: '1.5rem', backgroundColor: 'var(--bg-primary)' }}>
           <h3 style={{ fontSize: '0.875rem', fontWeight: '700', marginBottom: '1.5rem', color: 'var(--text-primary)' }}>APPROVAL WORKFLOW</h3>
           <button onClick={() => api.actions.batchApprove(['sector-9-audit', 'city-infra-phase-1', 'pop-census'])} style={{ width: '100%', padding: '0.875rem', backgroundColor: '#10b981', color: 'white', border: 'none', borderRadius: '4px', fontWeight: '600', marginBottom: '1rem', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
             <ShieldCheck size={18} /> Clear Validation Queue
           </button>
        </div>

        <div className="card" style={{ padding: '1.5rem' }}>
           <h3 style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '1.5rem', fontWeight: '700' }}>GIS SURVEY RESPONSE FIELD</h3>
           <MapPreview />
           <p style={{ fontSize: '0.75rem', color: '#64748b', marginTop: '1rem', textAlign: 'center' }}>Showing live positions of active team members</p>
        </div>
      </div>
    </div>
  );
};

export default SupervisorDashboard;
