import React from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './MapPreview.module.css';

const MapPreview = () => {
  const navigate = useNavigate();
  return (
    <div className={styles.mapCard}>
      <div className={styles.mapBackground}></div>
      <div className={styles.mapContent}>
        <div className={styles.titleArea}>
          <h3>GIS Live View</h3>
          <p>42 active coordinates</p>
        </div>
        <button className={styles.expandBtn} onClick={() => navigate('/gis-map')}>EXPAND</button>
      </div>
    </div>
  );
};

export default MapPreview;
