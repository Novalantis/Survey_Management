import React from 'react';
import { Search, Bell, Settings, LogOut, RefreshCw, User, Menu } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import styles from './Header.module.css';

const Header = ({ title = 'Dashboard Overview', subtitle = 'GLOBAL INSTANCE', toggleSidebar }) => {
  const { user, logout } = useAuth();
  const role = user?.role || 'Super Admin';

  const isSurveyor = role === 'Surveyor';

  const getInitials = (name) => {
    if (!name) return 'SA';
    const parts = name.split(' ');
    if (parts.length >= 2) return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
    return name.substring(0, 2).toUpperCase();
  };

  return (
    <header className={styles.header}>
      {isSurveyor ? (
        <div className={styles.breadcrumb}>
           <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
             {toggleSidebar && (
               <button className={styles.menuButton} onClick={toggleSidebar}>
                 <Menu size={20} />
               </button>
             )}
             <strong>Field Operations</strong>
           </div>
           <span>Surveyor ID: {user?.id || '8821'}</span>
        </div>
      ) : (
        <div className={styles.leftSection}>
          {toggleSidebar && (
            <button className={styles.menuButton} onClick={toggleSidebar}>
              <Menu size={20} />
            </button>
          )}
          <div style={{ display: 'flex', alignItems: 'center' }}>
            <h2 className={styles.pageTitle}>{title}</h2>
            {subtitle && <span className={styles.subtitle}>{subtitle}</span>}
          </div>
        </div>
      )}

      <div className={styles.rightSection}>
        {!isSurveyor && (
          <div className={styles.searchBox}>
            <Search size={16} color="#64748b" />
            <input type="text" placeholder="Search system logs..." />
          </div>
        )}

        {isSurveyor && (
          <div className={styles.syncStatus}>
             <div className={styles.syncLabels}>
                <span className={styles.syncTitle}>SYNC STATUS</span>
                <span className={styles.syncDesc}><span className={styles.onlineDot}></span> Online</span>
             </div>
             <RefreshCw size={18} className={styles.refreshIcon} />
          </div>
        )}

        <button className={styles.iconButton}>
          <Bell size={20} />
          <span className={styles.badge}></span>
        </button>

        <button className={styles.iconButton}>
          <Settings size={20} />
        </button>

        <div className={styles.userProfile}>
          {!isSurveyor && (
            <div className={styles.userInfo}>
              <span className={styles.userName}>{user?.name || 'Super Admin'}</span>
              <span className={styles.userRole}>{role.toUpperCase()}</span>
            </div>
          )}
          <div className={styles.avatar} style={{
            backgroundColor: role === 'Super Admin' ? '#0f172a' : 
                             role === 'Admin A' ? '#1d4ed8' : 
                             role === 'Admin B' ? '#047857' : 
                             role === 'Supervisor' ? '#b45309' : '#1e293b',
            color: 'white',
            fontWeight: '600',
            fontSize: '0.875rem'
          }}>
            {getInitials(user?.name || role)}
          </div>
        </div>

        {/* Global Logout Button */}
        <button className={styles.logoutBtn} onClick={logout} title="Logout">
          <LogOut size={18} color="#ef4444" />
        </button>
      </div>
    </header>
  );
};

export default Header;
