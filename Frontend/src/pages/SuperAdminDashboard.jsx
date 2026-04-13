import React, { useEffect, useState } from 'react';
import DashboardCards from '../components/DashboardCards';
import ActivityTable from '../components/ActivityTable';
import MapPreview from '../components/MapPreview';
import { ResponsiveContainer, BarChart, Bar, XAxis, Tooltip, Cell } from 'recharts';
import { CheckCircle2, AlertTriangle, ExternalLink } from 'lucide-react';
import { Database, Map as MapPreviewIcon, Settings, Server } from 'lucide-react';
import { api } from '../services/api';

const SuperAdminDashboard = () => {
  const [stats, setStats] = useState({ totalSurveys: '1,284', activeAgents: '42', healthScore: '99.9%', pendingOps: '12' });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboardData = async () => {
      setLoading(true);
      const fetchedStats = await api.surveys.getOverview();
      setStats(fetchedStats);
      setLoading(false);
    };
    fetchDashboardData();
  }, []);

  const data = [
    { time: '02:00', load: 45 }, { time: '04:00', load: 30 }, { time: '06:00', load: 60 },
    { time: '08:00', load: 40 }, { time: '10:00', load: 55 }, { time: '12:00', load: 45 },
    { time: '14:00', load: 70 }, { time: '16:00', load: 65 }, { time: '18:00', load: 60 },
    { time: '20:00', load: 35 }, { time: '22:00', load: 25 },
  ];

  if (loading) return <div style={{padding:'2rem'}}>Loading Data...</div>;

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '2rem' }}>
      <div style={{ flex: '1 1 min(100%, 600px)', minWidth: 0, display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <DashboardCards stats={stats} />
        
        <div className="card" style={{ padding: '1.5rem', backgroundColor: 'var(--bg-primary)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1.5rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem' }}>
            <h3 style={{ fontSize: '0.875rem', fontWeight: '700', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
              SYSTEM PERFORMANCE (REAL-TIME)
            </h3>
            <div style={{ display: 'flex', gap: '8px' }}>
              <span className="badge" style={{ backgroundColor: '#1e293b', color: 'white', padding: '0.25rem 0.5rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: '600' }}>CPU: 14%</span>
              <span className="badge" style={{ backgroundColor: '#b45309', color: 'white', padding: '0.25rem 0.5rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: '600' }}>RAM: 3.2GB</span>
            </div>
          </div>
          
          <div style={{ height: '200px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data}>
                <XAxis dataKey="time" hide />
                <Tooltip cursor={{fill: 'transparent'}} contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px rgba(0,0,0,0.1)' }} />
                <Bar dataKey="load" radius={[2, 2, 0, 0]}>
                  {data.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill="#e2e8f0" />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <ActivityTable />
      </div>

      <div style={{ flex: '1 1 320px', display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <div className="card" style={{ backgroundColor: 'var(--bg-sidebar)', color: 'white', padding: '1.5rem' }}>
          <h3 style={{ fontSize: '0.875rem', fontWeight: '700', letterSpacing: '0.5px', marginBottom: '1.5rem', display: 'flex', alignItems:'center', gap:'8px' }}>
             <Settings size={16} /> SYSTEM HEALTH CHECK
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div style={{ backgroundColor: 'rgba(255,255,255,0.05)', borderRadius: '4px', padding: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <CheckCircle2 size={18} color="#10b981" />
                <span style={{ fontSize: '0.875rem', fontWeight: '600' }}>API Gateway</span>
              </div>
              <span style={{ fontSize: '0.65rem', fontWeight: '700', color: '#10b981' }}>STABLE</span>
            </div>
            <div style={{ backgroundColor: 'rgba(255,255,255,0.05)', borderRadius: '4px', padding: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
               <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <AlertTriangle size={18} color="#f59e0b" />
                <span style={{ fontSize: '0.875rem', fontWeight: '600' }}>CDN Node (E-US)</span>
              </div>
              <span style={{ fontSize: '0.65rem', fontWeight: '700', color: '#f59e0b' }}>LATENCY</span>
            </div>
          </div>
        </div>

        <div className="card" style={{ padding: '1.5rem' }}>
           <h3 style={{ fontSize: '0.875rem', fontWeight: '700', marginBottom: '1.5rem', display: 'flex', justifyContent: 'space-between', color: 'var(--text-primary)' }}>
             MASTER CLUSTERS
             <ExternalLink size={16} color="var(--text-secondary)" />
           </h3>
           <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                 <div style={{ width: '40px', height: '40px', backgroundColor: '#f1f5f9', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent:'center' }}>
                   <Database size={20} color="#64748b" />
                 </div>
                 <div style={{ flex: 1 }}>
                   <div style={{ fontSize: '0.875rem', fontWeight: '600' }}>Municipal Entities</div>
                 </div>
                 <span style={{ backgroundColor: '#e0ebff', color: '#1d4ed8', padding: '2px 8px', borderRadius: '12px', fontSize: '0.75rem', fontWeight: '700' }}>v2.4</span>
              </div>
           </div>
        </div>
        <MapPreview />
      </div>
    </div>
  );
};

export default SuperAdminDashboard;
