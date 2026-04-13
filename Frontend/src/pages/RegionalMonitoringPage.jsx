import React, { useState, useEffect } from 'react';
import MapPreview from '../components/MapPreview';
import { ResponsiveContainer, BarChart, Bar, XAxis, Tooltip, Cell, YAxis } from 'recharts';
import { api } from '../services/api';

const RegionalMonitoringPage = () => {
  const [performanceData, setPerformanceData] = useState([]);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const data = await api.reports.getAnalytics();
        if (Array.isArray(data) && data.length > 0) {
          setPerformanceData(data);
        } else {
          setPerformanceData([
            { region: 'Northern Sector', completion: 85, accuracy: 92, activeSurveyors: 14 },
            { region: 'Southern Hub', completion: 42, accuracy: 88, activeSurveyors: 6 },
            { region: 'Eastern Seaboard', completion: 76, accuracy: 95, activeSurveyors: 11 },
            { region: 'Western Plains', completion: 91, accuracy: 90, activeSurveyors: 18 }
          ]);
        }
      } catch (e) {
        setPerformanceData([]);
      }
    };
    fetchAnalytics();
  }, []);

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '2rem' }}>
      
      <div>
        <h1 style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)', marginBottom: '0.5rem' }}>Regional Operations Control</h1>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Macro-level view of sector performance, geographical density, and force distribution.</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
        <div className="card" style={{ padding: '1.5rem' }}>
           <h3 style={{ fontSize: '0.875rem', fontWeight: '700', color: '#64748b', marginBottom: '1.5rem' }}>SECTOR COMPLETION RATES (%)</h3>
           <div style={{ width: '100%', height: '300px' }}>
             <ResponsiveContainer width="100%" height="100%">
                <BarChart data={performanceData} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
                  <XAxis dataKey="region" axisLine={false} tickLine={false} tick={{fill: '#94a3b8', fontSize: 10}} />
                  <YAxis axisLine={false} tickLine={false} tick={{fill: '#94a3b8', fontSize: 10}} />
                  <Tooltip cursor={{fill: 'transparent'}} />
                  <Bar dataKey="completion" radius={[4, 4, 0, 0]}>
                    {performanceData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.completion > 80 ? '#10b981' : entry.completion > 50 ? '#f59e0b' : '#ef4444'} />
                    ))}
                  </Bar>
                </BarChart>
             </ResponsiveContainer>
           </div>
        </div>

        <div className="card" style={{ padding: '1.5rem' }}>
           <h3 style={{ fontSize: '0.875rem', fontWeight: '700', color: '#64748b', marginBottom: '1.5rem' }}>DENSITY MAPPING</h3>
           <MapPreview />
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem' }}>
         {performanceData.map((item, idx) => (
           <div key={idx} className="card" style={{ padding: '1.5rem' }}>
              <div style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '700', marginBottom: '0.5rem' }}>{item.region?.toUpperCase()}</div>
              
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: '1rem' }}>
                <div style={{ fontSize: '2rem', fontWeight: '700', color: '#0f172a' }}>{item.accuracy}%</div>
                <div style={{ fontSize: '0.75rem', color: '#10b981', fontWeight: '600' }}>ACCURACY</div>
              </div>

              <div style={{ marginTop: 'auto', borderTop: '1px solid #f1f5f9', paddingTop: '1rem', display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ fontSize: '0.75rem', color: '#64748b' }}>Active Force</span>
                <span style={{ fontSize: '0.75rem', fontWeight: '700', color: '#0f172a' }}>{item.activeSurveyors} Agents</span>
              </div>
           </div>
         ))}
      </div>

    </div>
  );
};

export default RegionalMonitoringPage;
