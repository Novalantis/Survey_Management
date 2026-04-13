import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { 
  LayoutDashboard, Users, ShieldCheck, Database, Settings, ActivitySquare, 
  BarChart3, Map as MapIcon, Plus, LogOut, ShieldAlert,
  ClipboardList, CheckSquare, Activity, HelpCircle, ArrowUpRight,
  FileEdit, FolderOpenDot, History, AlertOctagon, Building
} from 'lucide-react';
import styles from './Sidebar.module.css';

const Sidebar = ({ isOpen = true }) => {
  const { user, logout } = useAuth();
  const role = user?.role || 'Super Admin';

  const handleLogout = async (e) => {
    e.preventDefault();
    await logout();
  };

  const getNavItems = () => {
    switch(role) {
      case 'Admin A':
        return [
          { name: 'Dashboard Overview', path: '/admin-a/dashboard', icon: <LayoutDashboard size={20} /> },
          { name: 'Regional Monitoring', path: '/admin-a/regional-management', icon: <MapIcon size={20} /> },
          { name: 'Group Management', path: '/admin-a/group-management', icon: <Users size={20} /> },
          { name: 'Survey Allocation', path: '/admin-a/survey-allocation', icon: <ClipboardList size={20} /> },
          { name: 'Reports Overview', path: '/admin-a/reports', icon: <BarChart3 size={20} /> },
        ];
      case 'Admin B':
        return [
          { name: 'Dashboard Overview', path: '/admin-b/dashboard', icon: <LayoutDashboard size={20} /> },
          { name: 'Assigned Surveys', path: '/admin-b/survey-allotment', icon: <ClipboardList size={20} /> },
          { name: 'Submission Monitoring', path: '/admin-b/submission-monitoring', icon: <Users size={20} /> },
          { name: 'Approval Panel', path: '/admin-b/approval-panel', icon: <ShieldCheck size={20} /> },
          { name: 'GIS Map View', path: '/admin-b/gis-map', icon: <MapIcon size={20} /> },
        ];
      case 'Supervisor':
        return [
          { name: 'Dashboard Overview', path: '/supervisor/dashboard', icon: <LayoutDashboard size={20} /> },
          { name: 'Team Allocation', path: '/supervisor/allocation', icon: <Users size={20} /> },
          { name: 'Live Monitoring', path: '/supervisor/monitoring', icon: <ActivitySquare size={20} /> },
          { name: 'Validation Queue', path: '/supervisor/validation', icon: <CheckSquare size={20} /> },
          { name: 'GIS Operations', path: '/supervisor/gis-map', icon: <MapIcon size={20} /> },
        ];
      case 'Surveyor':
        return [
          { name: 'Dashboard Overview', path: '/surveyor/dashboard', icon: <LayoutDashboard size={20} /> },
          { name: 'Assigned Surveys', path: '/surveyor/assigned-surveys', icon: <ClipboardList size={20} /> },
          { name: 'Fill Survey', path: '/surveyor/fill-survey', icon: <FileEdit size={20} /> },
          { name: 'Draft Responses', path: '/surveyor/draft-responses', icon: <FolderOpenDot size={20} /> },
          { name: 'Submission History', path: '/surveyor/submission-history', icon: <History size={20} /> },
          { name: 'Rejected Surveys', path: '/surveyor/rejected-surveys', icon: <AlertOctagon size={20} /> },
        ];
      case 'Super Admin':
      default:
        return [
          { name: 'Dashboard Overview', path: '/super-admin/dashboard', icon: <LayoutDashboard size={20} /> },
          { name: 'User Management', path: '/user-management', icon: <Users size={20} /> },
          { name: 'Role Management', path: '/role-management', icon: <ShieldCheck size={20} /> },
          { name: 'Master Data', path: '/master-data', icon: <Database size={20} /> },
          { name: 'System Configuration', path: '/system-configuration', icon: <Settings size={20} /> },
          { name: 'Survey Monitoring', path: '/survey-monitoring', icon: <ActivitySquare size={20} /> },
          { name: 'Reports', path: '/reports', icon: <BarChart3 size={20} /> },
          { name: 'GIS Map View', path: '/gis-map', icon: <MapIcon size={20} /> },
        ];
    }
  };

  const navItems = getNavItems();

  return (
    <aside className={`${styles.sidebar} ${isOpen ? '' : styles.closed}`}>
      <div className={styles.logoArea}>
        {role === 'Surveyor' ? (
          <div className={styles.logoText}>
            <h1>Survey Management</h1>
            <span>PLATFORM</span>
          </div>
        ) : (
          <>
            <div className={styles.logoIcon}>
              <ShieldAlert size={16} strokeWidth={3} />
            </div>
            <div className={styles.logoText}>
              <h1>Survey Management</h1>
              <span>{role === 'Super Admin' ? 'Platform' : 'INSTITUTIONAL PRECISION'}</span>
            </div>
          </>
        )}
      </div>

      <nav className={styles.nav}>
        {navItems.map((item) => (
          <NavLink
            key={item.name}
            to={item.path}
            className={({ isActive }) => 
              `${styles.navItem} ${isActive ? styles.active : ''}`
            }
          >
            {item.icon}
            {item.name}
          </NavLink>
        ))}
      </nav>

      <div className={styles.bottomSection}>
        {role === 'Surveyor' ? (
           <>
             <a href="#" className={styles.footerGhostLink}>
               <HelpCircle size={18} /> Help Center
             </a>
             <a href="#" onClick={handleLogout} className={styles.footerGhostLink} style={{color: '#ef4444'}}>
               <LogOut size={18} /> Logout
             </a>
           </>
        ) : role === 'Admin B' || role === 'Admin A' || role === 'Supervisor' ? (
           <>
             <a href="#" className={styles.footerHighlightLink}>
               <span>Operational Briefing</span>
               <ArrowUpRight size={16} />
             </a>
             <div className={styles.footerLinksGroup}>
               <a href="#" className={styles.footerGhostLink}>
                 <HelpCircle size={16} /> Help Center
               </a>
               <a href="#" onClick={handleLogout} className={styles.footerGhostLink} style={{color: '#ef4444'}}>
                 <LogOut size={16} /> Logout
               </a>
             </div>
           </>
        ) : (
          <>
            <button className={styles.newSurveyBtn} onClick={() => console.log('[UI Handler] Opening New Survey creation wizard')}>
              <Plus size={16} />
              New Survey
            </button>
            <div className={styles.footerLinksGroup}>
              <button className={styles.footerLink} onClick={() => console.log('[UI Handler] Opening Security Logs panel')}>
                <ShieldAlert size={18} />
                Security Logs
              </button>
              <a href="#" onClick={handleLogout} className={styles.footerLink} style={{color: '#ef4444'}}>
                <LogOut size={18} />
                Logout
              </a>
            </div>
          </>
        )}
      </div>
    </aside>
  );
};

export default Sidebar;
