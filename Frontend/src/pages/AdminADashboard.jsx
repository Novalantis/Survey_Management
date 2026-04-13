import React, { useState, useEffect } from 'react';
import DashboardCards from '../components/DashboardCards';
import ActivityTable from '../components/ActivityTable';
import MapPreview from '../components/MapPreview';
import { api } from '../services/api';

const AdminADashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      const overview = await api.surveys.getOverview('Admin A');
      setStats({
        totalSurveys: '612', 
        activeAgents: '18',
        healthScore: '98.5%',
        pendingOps: '4'
      });
      setLoading(false);
    };
    fetchData();
  }, []);

  if (loading) return <div style={{padding:'2rem'}}>Syncing Regional Data...</div>;

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '2rem' }}>
      
      {/* Left Column */}
      <div style={{ flex: '1 1 min(100%, 600px)', minWidth: 0, display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)' }}>Regional Monitoring Overview</h2>
        <DashboardCards stats={stats} />
        
        {/* Survey Allocation Preview Widget */}
        <div className="card" style={{ padding: '1.5rem' }}>
          <h3 style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '1rem', fontWeight: '700' }}>SURVEY ALLOCATION STATUS</h3>
          <div style={{ display: 'flex', gap: '1rem' }}>
             <div style={{ flex: 1, backgroundColor: '#f8fafc', padding: '1rem', borderRadius: '8px' }}>
               <div style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '600' }}>SECTOR NORTH</div>
               <div style={{ fontSize: '1.5rem', fontWeight: '700', color: '#0f172a' }}>244 units</div>
             </div>
             <div style={{ flex: 1, backgroundColor: '#f8fafc', padding: '1rem', borderRadius: '8px' }}>
               <div style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '600' }}>SECTOR SOUTH</div>
               <div style={{ fontSize: '1.5rem', fontWeight: '700', color: '#0f172a' }}>368 units</div>
             </div>
          </div>
        </div>

        <h3 style={{ fontSize: '1rem', fontWeight: '700', color: 'var(--text-primary)' }}>Regional Group Management</h3>
        <ActivityTable />
      </div>

      {/* Right Column */}
      <div style={{ flex: '1 1 320px', display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <div className="card" style={{ padding: '1.5rem' }}>
           <h3 style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '1.5rem', fontWeight: '700' }}>GIS REGIONAL VISUALIZATION</h3>
           <MapPreview />
        </div>
        
        <div className="card" style={{ padding: '1.5rem' }}>
          <h3 style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '1.5rem', fontWeight: '700' }}>REGIONAL ACTIVITY TIMELINE</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div style={{ borderLeft: '2px solid #e2e8f0', paddingLeft: '1rem' }}>
              <span style={{ fontSize: '0.75rem', color: '#94a3b8' }}>10 mins ago</span>
              <p style={{ fontSize: '0.875rem', margin: '0.25rem 0', fontWeight: '600' }}>Sector North Team dispatched</p>
            </div>
            <div style={{ borderLeft: '2px solid #e2e8f0', paddingLeft: '1rem' }}>
              <span style={{ fontSize: '0.75rem', color: '#94a3b8' }}>1 hr ago</span>
              <p style={{ fontSize: '0.875rem', margin: '0.25rem 0', fontWeight: '600' }}>New Allocation Batch Approved</p>
            </div>
          </div>
        </div>
      </div>
      
    </div>
  );
};

export default AdminADashboard;
