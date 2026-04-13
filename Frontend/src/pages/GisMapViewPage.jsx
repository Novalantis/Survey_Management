import React from 'react';
import FilterPanel from '../components/FilterPanel';
import MapPreview from '../components/MapPreview';

const GisMapViewPage = () => {
  const filters = [
    { key: 'region', label: 'Sector Overlay', type: 'select', options: ['Northern Sector', 'Southern Hub', 'Eastern Seaboard', 'Western Plains'] },
    { key: 'layer', label: 'Map Layer', type: 'select', options: ['Satellite', 'Topographical', 'Streets'] },
    { key: 'status', label: 'Marker Status', type: 'toggle', options: ['Live', 'Offline', 'Alerts'] },
  ];

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr) 300px', gap: '2rem', height: 'calc(100vh - 120px)' }}>
      
      {/* Map Container */}
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <div style={{ marginBottom: '1.5rem' }}>
          <h1 style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)', marginBottom: '0.5rem' }}>Global GIS Visualization</h1>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Interact with geo-tagged entities and force unit deployments.</p>
        </div>

        <div className="card" style={{ flex: 1, padding: '0.5rem', display: 'flex', flexDirection: 'column' }}>
           <div style={{ flex: 1, width: '100%', minHeight: '400px', borderRadius: '8px', overflow: 'hidden' }}>
              <MapPreview />
           </div>
        </div>
      </div>

      {/* Constraints Panel */}
      <div>
         <FilterPanel filters={filters} onFilterChange={(k, v) => console.log('Map Filter:', k, v)} />
      </div>
    
    </div>
  );
};

export default GisMapViewPage;
