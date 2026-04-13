import React, { useState } from 'react';
import DataTable from '../components/DataTable';
import { CheckCircle2, Eye } from 'lucide-react';

const ValidationQueueTable = () => {
  const [data, setData] = useState([
    { id: 'VAL-01', surveyId: 'SUB-994', issue: 'Missing boundary image', severity: 'HIGH', submittedBy: 'Elena Jenkins' },
    { id: 'VAL-02', surveyId: 'SUB-998', issue: 'GPS coordinates mismatch', severity: 'MEDIUM', submittedBy: 'Liam Chen' },
  ]);

  const columns = [
    { key: 'id', label: 'VAL ID', width: '100px' },
    { key: 'surveyId', label: 'SURVEY REF' },
    { key: 'issue', label: 'DETECTED ANOMALY' },
    { key: 'submittedBy', label: 'SURVEYOR' },
    { 
      key: 'severity', 
      label: 'SEVERITY',
      render: (row) => (
        <span className={`status-badge ${row.severity === 'HIGH' ? 'status-rejected' : 'status-approved'}`}>
          {row.severity}
        </span>
      )
    }
  ];

  const handleAction = (row) => {
    return (
      <div style={{display: 'flex', gap: '0.5rem', justifyContent: 'center'}}>
        <button 
          onClick={() => alert(`Viewing validation logic for ${row.surveyId}`)}
          style={{background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', padding: '4px'}}
        ><Eye size={18} /></button>
        <button 
          onClick={() => alert(`Forcing approval for ${row.surveyId}`)}
          style={{background: 'none', border: 'none', color: '#10b981', cursor: 'pointer', padding: '4px'}}
        ><CheckCircle2 size={18} /></button>
      </div>
    );
  };

  return (
    <DataTable 
      data={data} 
      columns={columns} 
      renderActions={handleAction}
    />
  );
};

export default ValidationQueueTable;
