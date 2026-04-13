import React, { useState } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import Sidebar from '../components/Sidebar';
import Header from '../components/Header';
import { useAuth } from '../context/AuthContext';
import styles from './DashboardLayout.module.css';

const DashboardLayout = () => {
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const location = useLocation();
  const { user } = useAuth();
  const role = user?.role || 'Super Admin';
  
  const getHeaderTitle = (pathname) => {
    if (pathname.includes('/user-management')) return 'User Management';
    if (pathname.includes('/gis-map')) return 'GIS Map View';
    if (pathname.includes('/system-configuration')) return 'System Configuration';
    if (pathname.includes('/master-data')) return 'Master Data';
    if (pathname.includes('/reports')) return 'Reports Overview';
    if (pathname.includes('/survey-monitoring')) return 'Survey Monitoring';
    if (pathname.includes('/regional-management')) return 'Regional Monitoring';
    if (pathname.includes('/group-management')) return 'Group Management';
    if (pathname.includes('/survey-allocation') || pathname.includes('/survey-allotment')) return 'Survey Allocation';
    if (pathname.includes('/submission-monitoring')) return 'Submission Monitoring';
    if (pathname.includes('/approval-panel')) return 'Approval Panel';
    if (pathname.includes('/validation')) return 'Validation Queue';
    return 'Dashboard Overview';
  };

  const getSubtitle = () => {
    switch (role) {
      case 'Admin A': return 'REGIONAL HEADQUARTERS';
      case 'Admin B': return 'OPERATIONAL SECTOR';
      case 'Supervisor': return 'FIELD TEAM LEAD';
      case 'Surveyor': return '';
      case 'Super Admin': 
      default: return 'GLOBAL INSTANCE';
    }
  };

  return (
    <div className={`${styles.layout} ${isSidebarOpen ? '' : styles.sidebarClosed}`}>
      <Sidebar isOpen={isSidebarOpen} />
      <div className={styles.mainContent}>
        <Header 
          title={getHeaderTitle(location.pathname)} 
          subtitle={getSubtitle()} 
          toggleSidebar={() => setIsSidebarOpen(!isSidebarOpen)}
        />
        <main className={styles.pageContainer}>
          <Outlet />
        </main>
      </div>
    </div>
  );
};

export default DashboardLayout;
