import React from 'react';
import { Filter, Search } from 'lucide-react';
import { api } from '../services/api';
import styles from './FilterPanel.module.css';

const FilterPanel = ({ filters = [], onFilterChange = () => {}, onApply = null }) => {
  const handleApplyClick = async () => {
    if (onApply) {
      onApply();
    } else {
      await api.surveys.applyFilters(filters);
    }
  };
  return (
    <div className={styles.filterSidebar}>
      <div className={styles.filterHeader}>
         <span>FILTERS</span>
         <Filter size={18} color="#64748b" />
      </div>

      <div className={styles.filterGroup}>
         <label className={styles.filterLabel}>SEARCH</label>
         <div className={styles.searchWrapper}>
           <Search size={14} className={styles.searchIcon} />
           <input type="text" className={styles.filterInput} placeholder="Keywords..." />
         </div>
      </div>

      {filters.map((filter, idx) => (
        <div key={idx} className={styles.filterGroup}>
           <label className={styles.filterLabel}>{filter.label.toUpperCase()}</label>
           {filter.type === 'select' ? (
             <select className={styles.filterSelect} onChange={(e) => onFilterChange(filter.key, e.target.value)}>
               <option value="">All {filter.label}</option>
               {filter.options.map((opt, i) => (
                 <option key={i} value={opt.value || opt}>{opt.label || opt}</option>
               ))}
             </select>
           ) : filter.type === 'toggle' ? (
             <div className={styles.priorityToggleGroup}>
                {filter.options.map((opt, i) => (
                   <button key={i} className={styles.priorityToggleBtn}>{opt}</button>
                ))}
             </div>
           ) : null}
        </div>
      ))}

      <button className={styles.applyBtn} onClick={handleApplyClick}>Apply Protocols</button>
    </div>
  );
};

export default FilterPanel;
