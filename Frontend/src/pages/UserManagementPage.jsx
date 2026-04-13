import React, { useState, useRef, useEffect } from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useError } from '../context/ErrorContext';
import { handleApiError, handleValidationError } from '../utils/errorHandler';
import DataTable from '../components/DataTable';
import { api } from '../services/api';
import { ChevronDown, Edit2, UserX, ShieldAlert, KeyRound, Save } from 'lucide-react';
import styles from './UserManagementPage.module.css';

const USER_EMAIL_REGEX = new RegExp('^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$');
const USER_PHONE_REGEX = /^\+?[\d\s()-]{7,}$/;

const UserManagementPage = () => {
  const { user } = useAuth();
  const { showError } = useError();
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    const fetchUsers = async () => {
      setLoading(true);
      try {
        const data = await api.users.getAll();
        // Fallback for demo purpose if API returns nothing or is unreachable
        setUsers(Array.isArray(data) ? data : []);
      } catch (e) {
        setUsers([]);
      } finally {
        setLoading(false);
      }
    };
    fetchUsers();
  }, []);
  const formRef = useRef(null);
  
  if (user?.role !== 'Super Admin') {
    return <Navigate to="/login" replace />;
  }

  const columns = [
    { key: 'name', label: 'NAME', render: (row) => (
       <div>
         <div style={{ fontWeight: '600', color: '#0f172a' }}>{row.name}</div>
         <div style={{ fontSize: '0.75rem', color: '#64748b' }}>{row.email}</div>
       </div>
    ) },
    { key: 'role', label: 'ROLE', render: (row) => (
      <span style={{ fontWeight: '600' }}>{row.role}</span>
    ) },
    { key: 'status', label: 'STATUS', render: (row) => (
      <span className={`status-badge ${row.status === 'ACTIVE' ? 'status-approved' : 'status-rejected'}`}>
        {row.status}
      </span>
    ) },
    { key: 'lastLogin', label: 'LAST LOGIN' }
  ];

  const handleEditUser = async (userData) => {
    try {
      await api.users.update(userData.id, userData);
    } catch (err) {
      showError(handleApiError(err, 'Edit User'));
    }
  };

  const handleDeactivate = async (userData) => {
    try {
      await api.users.deactivate(userData.id);
    } catch (err) {
      showError(handleApiError(err, 'Deactivate User'));
    }
  };

  const handleAction = (row) => (
    <div style={{ display: 'flex', gap: '8px', justifyContent: 'center' }}>
      <button className={styles.actionIcon} title="Edit User" onClick={() => handleEditUser(row)}>
        <Edit2 size={16} color="#3b82f6" />
      </button>
      <button className={styles.actionIcon} title="Deactivate" onClick={() => handleDeactivate(row)}>
        <UserX size={16} color="#ef4444" />
      </button>
    </div>
  );

  const handleCreateUser = async () => {
    const form = formRef.current;
    const name = form?.querySelector('input[placeholder="John Doe"]')?.value;
    const email = form?.querySelector('input[type="email"]')?.value;
    const phone = form?.querySelector('input[type="tel"]')?.value;
    const role = form?.querySelector('select')?.value;
    const password = form?.querySelector('input[placeholder="Set Password"]')?.value;
    const confirmPassword = form?.querySelector('input[placeholder="Confirm Password"]')?.value;

    if (!name?.trim()) { showError(handleValidationError('Full Name', 'required')); return; }
    if (!email?.trim()) { showError(handleValidationError('Work Email', 'required')); return; }
    if (email && !USER_EMAIL_REGEX.test(email)) { showError(handleValidationError('Work Email', 'email')); return; }
    if (phone && !USER_PHONE_REGEX.test(phone)) { showError(handleValidationError('Phone Number', 'phone')); return; }
    if (!role) { showError(handleValidationError('Primary Role', 'required')); return; }
    
    if (password || confirmPassword) {
      if (password !== confirmPassword) {
        showError(handleValidationError('Passwords', 'password_mismatch'));
        return;
      }
    }

    try {
      const roleMap = {
        'Admin A': 'admin_a',
        'Admin B': 'admin_b',
        'Supervisor': 'supervisor',
        'Surveyor': 'surveyor'
      };
      
      const payload = { 
        name, 
        email, 
        phone: phone || '0000000000', // Backend expects phone
        role_name: roleMap[role] || 'surveyor', 
        password: password || 'temporary123' 
      };
      
      const response = await api.users.create(payload);
      const newUser = {
        id: response?.id || `USR-${Math.floor(Math.random()*1000)}`,
        name,
        email,
        phone: phone || '',
        role,
        status: form?.querySelector('input[type="checkbox"]')?.checked ? 'ACTIVE' : 'INACTIVE',
        lastLogin: 'Never'
      };
      setUsers(prev => [newUser, ...prev]);
      if (form) form.reset();
    } catch (err) {
      showError(handleApiError(err, 'Create User'));
    }
  };

  const handleResetPassword = async () => {
    try {
      await api.users.resetPassword('USR-00');
    } catch (err) {
      showError(handleApiError(err, 'Reset Password'));
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      <div>
        <h1 style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
          User Management
        </h1>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
          Secure module for allocating organizational personnel and assigning clearance levels.
        </p>
      </div>

      <div className={styles.pageLayout}>
        {/* Create/Edit User Form Panel */}
        <div className={styles.formCol}>
          <div className={styles.card}>
            <div className={styles.cardTitle}>
              <ShieldAlert size={20} color="#1e2b4d" />
              CREATE NEW USER
            </div>
            
            <form ref={formRef}>
              <div className={styles.inputGroup}>
                <label>Full Name *</label>
                <input type="text" className={styles.input} placeholder="John Doe" required />
              </div>
              
              <div className={styles.inputGroup}>
                <label>Work Email *</label>
                <input type="email" className={styles.input} placeholder="j.doe@org.gov" required />
              </div>

              <div className={styles.inputGroup}>
                <label>Phone Number</label>
                <input type="tel" className={styles.input} placeholder="+1 (555) 000-0000" />
              </div>

              <div className={styles.inputGroup}>
                <label>Primary Role *</label>
                <div className={styles.selectWrapper}>
                   <select className={styles.select} required>
                      <option value="">Select Role</option>
                      <option value="Admin A">Admin A</option>
                      <option value="Admin B">Admin B</option>
                      <option value="Supervisor">Supervisor</option>
                      <option value="Surveyor">Surveyor</option>
                   </select>
                   <ChevronDown size={18} className={styles.selectIcon} />
                </div>
              </div>

              <div className={styles.inputGroup}>
                <label>Access Credentials</label>
                <div style={{ display:'flex', gap:'0.5rem', marginBottom:'0.5rem' }}>
                  <input type="password" className={styles.input} placeholder="Set Password" />
                  <input type="password" className={styles.input} placeholder="Confirm Password" />
                </div>
              </div>

              <label className={styles.statusToggle}>
                <input type="checkbox" defaultChecked />
                <span>Active Account</span>
              </label>

              <div className={styles.btnGroup}>
                <button type="button" className={styles.primaryBtn} onClick={handleCreateUser}>
                  <Save size={16} style={{ marginRight:'6px', display:'inline-block', verticalAlign:'text-bottom' }}/> 
                  Create User
                </button>
                <button type="button" className={styles.secondaryBtn} onClick={handleResetPassword}>
                  Reset Pswd
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* Users Table Panel */}
        <div className={styles.tableCol}>
          <div className={styles.card}>
             <div className={styles.cardTitle} style={{ borderBottom: '1px solid #e2e8f0', paddingBottom: '1rem', marginBottom: '1rem' }}>
                PERSONNEL DIRECTORY
             </div>
             <DataTable columns={columns} data={users} renderActions={handleAction} onRowClick={(row) => console.log('clicked', row.name)} />
          </div>
        </div>
      </div>
    </div>
  );
};

export default UserManagementPage;
