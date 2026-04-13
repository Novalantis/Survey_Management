import React from 'react';
import ValidationQueueTable from '../components/ValidationQueueTable';
import { AlertTriangle, MapPin } from 'lucide-react';
import { api } from '../services/api';
import { useError } from '../context/ErrorContext';
import { handleApiError } from '../utils/errorHandler';

const ValidationQueuePage = () => {
  const { showError } = useError();

  const handleOverride = async () => {
    try {
      await api.actions.overrideApprove('SUB-994');
    } catch (err) {
      showError(handleApiError(err, 'Override Approval'));
    }
  };

  const handleReject = async () => {
    try {
      await api.actions.reject('SUB-994', 'Anomaly detected: Metadata Missing (0/0)');
    } catch (err) {
      showError(handleApiError(err, 'Submission Rejection'));
    }
  };
  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr) 350px', gap: '2rem' }}>
      
      {/* Left Column */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <div>
          <h1 style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)', marginBottom: '0.5rem' }}>Field Validation Queue</h1>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Review auto-flagged anomalies detected by survey management rules prior to approval workflow.</p>
        </div>

        <div className="card">
           <div style={{ padding: '1.5rem', borderBottom: '1px solid #e2e8f0' }}>
             <h3 style={{ fontSize: '0.875rem', fontWeight: '700', color: '#0f172a' }}>PENDING VALIDATIONS</h3>
           </div>
           <ValidationQueueTable />
        </div>
      </div>

      {/* Right Column (Question Answer Preview Panel) */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
         <div className="card" style={{ padding: '0', overflow: 'hidden' }}>
            <div style={{ padding: '1.5rem', backgroundColor: '#fefce8', borderBottom: '1px solid #fef08a' }}>
              <h3 style={{ fontSize: '0.875rem', fontWeight: '700', color: '#854d0e', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <AlertTriangle size={16} /> ANOMALY DETECTED
              </h3>
            </div>
            
            <div style={{ padding: '1.5rem' }}>
               <div style={{ marginBottom: '1.5rem' }}>
                 <p style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '700', marginBottom: '0.5rem' }}>SURVEY REF</p>
                 <p style={{ fontSize: '1rem', fontWeight: '600', color: '#0f172a' }}>SUB-994</p>
               </div>
               
               <div style={{ marginBottom: '1.5rem', padding: '1rem', backgroundColor: '#f8fafc', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
                 <p style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: '700', marginBottom: '0.5rem' }}>Q: Upload Boundary Geo-Tagged Photo</p>
                 <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#ef4444' }}>
                   <MapPin size={16} /> <span style={{ fontSize: '0.875rem', fontWeight: '600' }}>Metadata Missing (0/0)</span>
                 </div>
               </div>

               <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  <button onClick={handleOverride} style={{ padding: '0.75rem', backgroundColor: '#10b981', color: 'white', border: 'none', borderRadius: '4px', fontWeight: '600', cursor: 'pointer' }}>Forced Override & Approve</button>
                  <button onClick={handleReject} style={{ padding: '0.75rem', backgroundColor: 'transparent', color: '#dc2626', border: '1px solid #fecaca', borderRadius: '4px', fontWeight: '600', cursor: 'pointer' }}>Reject for Correction</button>
               </div>
            </div>
         </div>
      </div>
    </div>
  );
};

export default ValidationQueuePage;
