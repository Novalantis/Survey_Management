import React, { useState, useEffect } from 'react';
import DataTable from '../components/DataTable';
import FilterPanel from '../components/FilterPanel';
import { api } from '../services/api';

const SurveyMonitoringPage = () => {
  const [submissions, setSubmissions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchSubmissions = async () => {
      setLoading(true);
      try {
        const data = await api.responses.getAll();
        setSubmissions(Array.isArray(data) ? data : []);
      } catch (e) {
        setSubmissions([]);
      } finally {
        setLoading(false);
      }
    };
    fetchSubmissions();
  }, []);
  const columns = [
    { key: 'id', label: 'SUBMISSION ID' },
    { key: 'surveyor', label: 'SURVEYOR' },
    { key: 'region', label: 'REGION' },
    { key: 'date', label: 'TIMESTAMP' },
    { 
      key: 'status', 
      label: 'STATUS',
      render: (row) => {
        let sc = '';
        if (row.status === 'APPROVED') sc = 'status-approved';
        if (row.status === 'REJECTED') sc = 'status-rejected';
        if (row.status === 'PENDING') sc = 'status-draft';
        return <span className={`status-badge ${sc}`}>{row.status}</span>;
      }
    }
  ];

  const handleAction = (row) => (
    <button onClick={() => alert(`View Details for ${row.id}`)} style={{background: '#1e293b', color: 'white', border: 'none', padding: '0.4rem 0.8rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: '600', cursor: 'pointer'}}>
      VIEW
    </button>
  );

  const filters = [
    { key: 'region', label: 'Region', type: 'select', options: ['Northern Sector', 'Southern Hub', 'Eastern Seaboard', 'Western Plains'] },
    { key: 'status', label: 'Status', type: 'select', options: ['PENDING', 'APPROVED', 'REJECTED'] },
    { key: 'date', label: 'Date Range', type: 'toggle', options: ['Today', '7D', '30D'] },
  ];

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr) 300px', gap: '2rem' }}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <div>
            <h1 style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)', marginBottom: '0.5rem' }}>Survey Monitoring Pipeline</h1>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Live tracking of all global survey submissions and their operational status.</p>
          </div>
          <button 
            onClick={() => alert("Exporting data")}
            style={{ background: 'white', color: '#0f172a', border: '1px solid #cbd5e1', padding: '0.5rem 1rem', borderRadius: '6px', fontWeight: '600', display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}
          >
            EXPORT LOG
          </button>
        </div>

        <div className="card">
           <DataTable columns={columns} data={submissions} renderActions={handleAction} />
        </div>
      </div>

      <div>
        <FilterPanel filters={filters} onFilterChange={(k, v) => console.log('Filter:', k, v)} />
      </div>
    </div>
  );
};

export default SurveyMonitoringPage;
