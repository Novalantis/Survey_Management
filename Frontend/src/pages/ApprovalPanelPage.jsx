import React, { useState, useEffect } from 'react';
import DataTable from '../components/DataTable';
import ApprovalModal from '../components/ApprovalModal';
import { api } from '../services/api';
import { useError } from '../context/ErrorContext';
import { handleApiError, handleValidationError } from '../utils/errorHandler';
import { CheckCircle2, AlertTriangle, Filter } from 'lucide-react';

const ApprovalPanelPage = () => {
  const [modalOpen, setModalOpen] = useState(false);
  const [selectedSurvey, setSelectedSurvey] = useState(null);
  const [pendingData, setPendingData] = useState([]);
  const { showError } = useError();

  useEffect(() => {
    const fetchPendingData = async () => {
      try {
        const data = await api.responses.getAll('?status=pending');
        setPendingData(Array.isArray(data) ? data : []);
      } catch (e) {
        setPendingData([]);
      }
    };
    fetchPendingData();
  }, []);

  const columns = [
    { key: 'id', label: 'SUBMISSION ID' },
    { key: 'surveyor', label: 'SURVEYOR' },
    { key: 'date', label: 'TIMESTAMP' },
    { 
      key: 'status', 
      label: 'STATUS',
      render: (row) => <span className="status-badge status-draft">{row.status}</span>
    }
  ];

  const handleActionClick = (row) => {
    setSelectedSurvey(row.id);
    setModalOpen(true);
  };

  const actions = (row) => (
    <button 
       onClick={() => handleActionClick(row)}
       style={{background: '#0f172a', color: 'white', border: 'none', padding: '0.5rem 1rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: '600', cursor: 'pointer'}}
    >
      REVIEW FORM
    </button>
  );

  const handleApprove = async (remarks) => {
    try {
      await api.actions.approve(selectedSurvey, remarks);
      setModalOpen(false);
    } catch (err) {
      // API automatically triggers ErrorAlert via listener
    }
  };

  const handleReject = async (remarks) => {
    if (!remarks) {
      showError(handleValidationError('Rejection Remarks', 'required'));
      return;
    }
    try {
      await api.actions.reject(selectedSurvey, remarks);
      setModalOpen(false);
    } catch (err) {
      // API automatically triggers ErrorAlert
    }
  };
  
  const handleBatchApprove = async () => {
    try {
      const ids = pendingData.map(s => s.id);
      await api.actions.batchApprove(ids);
    } catch (err) {
      // API automatically triggers ErrorAlert
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h1 style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)', marginBottom: '0.5rem' }}>Approval Operations Panel</h1>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Review pending field submissions. Approvals mutate local status to sync with survey management platform.</p>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr) 300px', gap: '2rem' }}>
        <div className="card">
           <div style={{ padding: '1.5rem', borderBottom: '1px solid #e2e8f0', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
             <h3 style={{ fontSize: '0.875rem', fontWeight: '700', color: '#0f172a' }}>SUBMITTED RESPONSES QUEUE</h3>
           </div>
           <DataTable columns={columns} data={pendingData} renderActions={actions} />
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
           <div className="card" style={{ padding: '1.5rem', backgroundColor: '#f8fafc' }}>
              <h3 style={{ fontSize: '0.875rem', fontWeight: '700', color: '#64748b', marginBottom: '1rem' }}>BATCH PROTOCOLS</h3>
              <button onClick={handleBatchApprove} style={{ width: '100%', padding: '0.75rem', backgroundColor: '#10b981', color: 'white', border: 'none', borderRadius: '6px', fontWeight: '600', marginBottom: '0.5rem', cursor: 'pointer', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px' }}>
                <CheckCircle2 size={16} /> BATCH APPROVE QUEUE ({pendingData.length})
              </button>
           </div>
        </div>
      </div>

      <ApprovalModal 
        isOpen={modalOpen} 
        onClose={() => setModalOpen(false)}
        title="Review Submission Protocol"
        surveyId={selectedSurvey}
        onApprove={handleApprove}
        onReject={handleReject}
      />
    </div>
  );
};

export default ApprovalPanelPage;
