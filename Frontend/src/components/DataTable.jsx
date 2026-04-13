import React, { useState } from 'react';
import { ChevronLeft, ChevronRight, MoreVertical } from 'lucide-react';
import styles from './DataTable.module.css';

const DataTable = ({ 
  columns = [], 
  data = [], 
  onRowClick = () => {},
  renderActions = null 
}) => {
  const [currentPage, setCurrentPage] = useState(1);
  const rowsPerPage = 10;
  
  const totalPages = Math.ceil(data.length / rowsPerPage) || 1;
  const startIndex = (currentPage - 1) * rowsPerPage;
  const currentData = data.slice(startIndex, startIndex + rowsPerPage);

  return (
    <div className={styles.tableContainer}>
      <table className={styles.table}>
        <thead>
          <tr>
            {columns.map((col, idx) => (
              <th key={idx} style={{width: col.width || 'auto'}}>{col.label}</th>
            ))}
            {renderActions && <th style={{width: '80px', textAlign: 'center'}}>ACTIONS</th>}
          </tr>
        </thead>
        <tbody>
          {currentData.length === 0 ? (
            <tr>
              <td colSpan={columns.length + (renderActions ? 1 : 0)} style={{textAlign: 'center', padding: '2rem'}}>
                No data available
              </td>
            </tr>
          ) : (
            currentData.map((row, rowIdx) => (
              <tr key={rowIdx} onClick={() => onRowClick(row)} style={{ cursor: onRowClick ? 'pointer' : 'default' }}>
                {columns.map((col, colIdx) => (
                  <td key={colIdx}>
                    {col.render ? col.render(row) : row[col.key]}
                  </td>
                ))}
                {renderActions && (
                  <td style={{textAlign: 'center'}} onClick={e => e.stopPropagation()}>
                    {renderActions(row)}
                  </td>
                )}
              </tr>
            ))
          )}
        </tbody>
      </table>
      
      <div className={styles.pagination}>
        <span>SHOWING {Math.min(startIndex + 1, data.length)}-{Math.min(startIndex + rowsPerPage, data.length)} OF {data.length} ENTRIES</span>
        <div className={styles.pageControls}>
          <button 
            disabled={currentPage === 1} 
            onClick={() => setCurrentPage(prev => Math.max(1, prev - 1))}
            className={styles.pageBtn}
          >
            <ChevronLeft size={16} />
          </button>
          <span className={styles.pageNumber}>{currentPage} / {totalPages}</span>
          <button 
            disabled={currentPage === totalPages} 
            onClick={() => setCurrentPage(prev => Math.min(totalPages, prev + 1))}
            className={styles.pageBtn}
          >
            <ChevronRight size={16} />
          </button>
        </div>
      </div>
    </div>
  );
};

export default DataTable;
