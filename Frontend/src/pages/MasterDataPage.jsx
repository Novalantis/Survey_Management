import React, { useState } from 'react';
import DataTable from '../components/DataTable';
import { api } from '../services/api';
import { Plus, Edit2, Trash2, ShieldAlert } from 'lucide-react';

const MasterDataPage = () => {
  const [data, setData] = useState([
    { id: 'REG-001', name: 'Northern Sector', code: 'NSC', status: 'ACTIVE', lastModified: '2023-11-01' },
    { id: 'REG-002', name: 'Southern Hub', code: 'SHB', status: 'INACTIVE', lastModified: '2023-10-15' },
    { id: 'REG-003', name: 'Eastern Seaboard', code: 'ESB', status: 'ACTIVE', lastModified: '2023-11-02' },
    { id: 'REG-004', name: 'Western Plains', code: 'WPL', status: 'ACTIVE', lastModified: '2023-10-30' },
  ]);

  const columns = [
    { key: 'id', label: 'ID' },
    { key: 'name', label: 'REGION NAME' },
    { key: 'code', label: 'REGION CODE' },
    { key: 'lastModified', label: 'LAST MODIFIED' },
    { 
      key: 'status', 
      label: 'STATUS',
      render: (row) => (
        <span className={`status-badge ${row.status === 'ACTIVE' ? 'status-approved' : 'status-draft'}`}>
          {row.status}
        </span>
      )
    }
  ];

  const handleEdit = async (id) => {
    await api.masterData.editRecord(id);
  };

  const handleDelete = async (id) => {
    await api.masterData.deleteRecord(id);
    setData(prev => prev.filter(r => r.id !== id));
  };

  const handleAction = (row) => (
    <div style={{display: 'flex', gap: '8px', justifyContent: 'center'}}>
      <button onClick={() => handleEdit(row.id)} style={{background: 'none', border: 'none', color: '#3b82f6', cursor: 'pointer'}}><Edit2 size={16} /></button>
      <button onClick={() => handleDelete(row.id)} style={{background: 'none', border: 'none', color: '#ef4444', cursor: 'pointer'}}><Trash2 size={16} /></button>
    </div>
  );

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h1 style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)', marginBottom: '0.5rem' }}>Master Data Configuration</h1>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Manage administrative regions, operation groups, and global dictionary lookups.</p>
        </div>
        <button 
          onClick={() => console.log('[UI Handler] Open Add Record Modal')}
          style={{ background: '#0f172a', color: 'white', padding: '0.75rem 1.25rem', borderRadius: '6px', border: 'none', fontWeight: '600', display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}
        >
          <Plus size={18} /> ADD NEW RECORD
        </button>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr) 300px', gap: '2rem' }}>
         <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
            <div className="card">
               <div style={{ padding: '1.5rem', borderBottom: '1px solid #e2e8f0', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                 <h3 style={{ fontSize: '0.875rem', fontWeight: '700', color: '#0f172a' }}>ADMINISTRATIVE REGIONS</h3>
               </div>
               <DataTable columns={columns} data={data} renderActions={handleAction} />
            </div>
         </div>

         <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
            <div className="card" style={{ padding: '1.5rem', backgroundColor: '#f8fafc' }}>
               <h3 style={{ fontSize: '0.875rem', fontWeight: '700', color: '#0f172a', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
                 <ShieldAlert size={18} color="#ef4444" /> SYSTEM WARNINGS
               </h3>
               <p style={{ fontSize: '0.75rem', color: '#64748b' }}>
                 Modifying Sector Codes (e.g., 'NSC') may cause relational link breaks in actively synced mobile surveyor devices. Proceed with caution.
               </p>
            </div>
            
            <div className="card">
               <div style={{ padding: '1rem', borderBottom: '1px solid #e2e8f0' }}>
                 <h3 style={{ fontSize: '0.75rem', fontWeight: '700', color: '#64748b' }}>LOOKUP VALUES EDITOR</h3>
               </div>
               <div style={{ padding: '1rem' }}>
                 <button onClick={() => console.log('[UI Handler] Opening Crop Types Dictionary editor')} style={{ width: '100%', padding: '0.5rem', backgroundColor: '#f1f5f9', border: 'none', borderRadius: '4px', textAlign: 'left', fontWeight: '600', marginBottom: '0.5rem', cursor: 'pointer' }}>Crop Types Dictionary</button>
                 <button onClick={() => console.log('[UI Handler] Opening Infrastructure Classes editor')} style={{ width: '100%', padding: '0.5rem', backgroundColor: '#f1f5f9', border: 'none', borderRadius: '4px', textAlign: 'left', fontWeight: '600', cursor: 'pointer' }}>Infrastructure Classes</button>
               </div>
            </div>
         </div>
      </div>
    </div>
  );
};

export default MasterDataPage;
