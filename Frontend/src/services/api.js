import { handleApiError } from '../utils/errorHandler';

const BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';

let errorListener = null;

export const registerErrorListener = (listener) => {
  errorListener = listener;
};

const notifyError = (error, context) => {
  if (errorListener) {
    errorListener(handleApiError(error, context));
  }
};

const fetchWithAuth = async (url, options = {}) => {
  const token = localStorage.getItem('token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers
  };
  
  // Clean up if body is FormData
  if (options.body instanceof FormData) {
    delete headers['Content-Type'];
  }

  try {
    const response = await fetch(`${BASE_URL}${url}`, { ...options, headers });
    
    // Handle Blob/File responses
    if (response.headers.get('content-type')?.includes('application/octet-stream') || 
        response.headers.get('content-type')?.includes('text/csv')) {
      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
      return await response.blob();
    }

    // Handle 204 No Content
    if (response.status === 204) return { success: true };

    const result = await response.json();
    
    if (!response.ok || (result.success !== undefined && result.success === false)) {
      // If detail is an array (FastAPI validation error), pick the first message
      let errorMsg = result.detail || result.message || `HTTP error! status: ${response.status}`;
      if (Array.isArray(errorMsg)) {
        errorMsg = errorMsg.map(e => e.msg).join(', ');
      } else if (typeof errorMsg === 'object') {
        errorMsg = JSON.stringify(errorMsg);
      }
      throw new Error(errorMsg);
    }
    
    return result.data !== undefined ? result.data : result;
  } catch (error) {
    if (error.name === 'SyntaxError') {
       throw new Error('Server returned invalid JSON response');
    }
    throw error;
  }
};

export const api = {
  auth: {
    login: async (credentials) => {
      try {
        // Many FastAPI implementations use form data for OAuth2
        // Assuming JSON body per typical frontend setup unless specified
        const tokenRes = await fetchWithAuth('/auth/login', {
          method: 'POST',
          body: JSON.stringify({
             email_or_phone: credentials.email,
             password: credentials.password
          })
        });
        
        let token = tokenRes.access_token || tokenRes.token;
        if (!token) throw new Error('No access token received');
        
        localStorage.setItem('token', token);
        
        // Fetch full user profile
        const userRes = await fetchWithAuth('/users/me', { method: 'GET' });
        
        // Normalize user for frontend
        const normalizedUser = {
          ...userRes,
          // Map backend snake_case role names to frontend labels
          role: {
            'super_admin': 'Super Admin',
            'admin_a': 'Admin A',
            'admin_b': 'Admin B',
            'supervisor': 'Supervisor',
            'surveyor': 'Surveyor'
          }[userRes.role?.role_name] || userRes.role?.role_name || 'Surveyor'
        };
        
        return {
          user: normalizedUser,
          token: token
        };
      } catch (err) {
        notifyError(err, 'Login');
        throw err;
      }
    },
    logout: async () => {
      try {
        await fetchWithAuth('/auth/logout', { method: 'POST' });
        return { success: true };
      } catch (e) {
        return { success: true };
      }
    }
  },
  
  users: {
    getAll: async (filters = "") => {
      try {
        return await fetchWithAuth(`/users${filters}`);
      } catch (err) {
        notifyError(err, 'Get Users');
        return [];
      }
    },
    getStats: async () => {
      // Assuming overview or fallback calculation
      try {
        const users = await fetchWithAuth(`/users`);
        return { 
           active: users?.filter(u => u.status === 'ACTIVE').length || 0,
           suspended: users?.filter(u => u.status === 'INACTIVE').length || 0,
           pending: 0
        };
      } catch (err) {
        return { active: 0, suspended: 0, pending: 0 };
      }
    },
    create: async (userData) => {
      try {
        // Many roles go to the admin endpoint in this backend
        const isAdminRole = ['super_admin', 'admin_a', 'admin_b', 'supervisor'].includes(userData.role_name);
        // Use /admins for administrative creation if role_name is provided
        const endpoint = isAdminRole ? '/users/admins' : '/users';
        
        return await fetchWithAuth(endpoint, {
          method: 'POST',
          body: JSON.stringify(userData)
        });
      } catch (err) {
        notifyError(err, 'User Provisioning');
        throw err;
      }
    },
    update: async (id, userData) => {
      try {
        return await fetchWithAuth(`/users/${id}`, {
          method: 'PUT',
          body: JSON.stringify(userData)
        });
      } catch (err) {
        notifyError(err, 'Update User');
        throw err;
      }
    },
    deactivate: async (id) => {
      try {
        return await fetchWithAuth(`/users/${id}`, {
          method: 'DELETE'
        });
      } catch (err) {
        notifyError(err, 'Deactivate User');
        throw err;
      }
    },
    resetPassword: async (id) => {
      try {
        return await fetchWithAuth(`/users/${id}/reset-password`, {
          method: 'POST'
        });
      } catch (err) {
        notifyError(err, 'Reset Password');
        throw err;
      }
    }
  },

  surveys: {
    getAll: async () => {
      try {
        return await fetchWithAuth('/surveys');
      } catch (err) {
        return [];
      }
    },
    getOverview: async (role) => {
      try {
        const dashboard = await fetchWithAuth('/analytics/dashboard/overview');
        return dashboard || { 
          totalSurveys: '1,284', 
          activeAgents: '42', 
          healthScore: '99.9%', 
          pendingOps: '12',
          totalAssigned: '12',
          inProgress: '4',
          submitted: '6',
          approved: '2',
          rejected: '1'
        };
      } catch (err) {
        return { 
          totalSurveys: '0', 
          activeAgents: '0', 
          healthScore: 'N/A', 
          pendingOps: '0',
          totalAssigned: '0',
          inProgress: '0',
          submitted: '0',
          approved: '0',
          rejected: '0'
        };
      }
    },
    getRecent: async () => {
        try {
            return await fetchWithAuth('/surveys');
        } catch (err) {
            return [];
        }
    },
    startNew: async () => {
      try {
        return await fetchWithAuth('/surveys', {
            method: 'POST',
            body: JSON.stringify({ title: 'New Survey Draft', description: '' })
        });
      } catch (err) {
        notifyError(err, 'Start Survey');
        throw err;
      }
    },
    uploadMedia: async (fileData) => {
      try {
        // fileData is expected to be FormData
        return await fetchWithAuth('/media/upload', {
          method: 'POST',
          body: fileData
        });
      } catch (err) {
        notifyError(err, 'Media Upload');
        throw err;
      }
    }
  },

  responses: {
     getAll: async (filters = "") => {
         try {
             return await fetchWithAuth(`/responses${filters}`);
         } catch (err) {
             return [];
         }
     },
     getDrafts: async () => {
        try {
            const data = await fetchWithAuth(`/responses?status=draft`);
            return data || [];
        } catch (err) {
            return [];
        }
    }
  },

  assignments: {
    getAssigned: async () => {
        const userStr = localStorage.getItem('user');
        if (!userStr) return [];
        try {
            const user = JSON.parse(userStr);
            return await fetchWithAuth(`/users/${user.id}/assignments`);
        } catch (e) {
            return [];
        }
    }
  },

  actions: {
    approve: async (id, remarks) => {
      try {
        return await fetchWithAuth(`/approvals/${id}/approve`, {
          method: 'POST',
          body: JSON.stringify({ remarks })
        });
      } catch (err) {
        notifyError(err, 'Approval Workflow');
        throw err;
      }
    },
    reject: async (id, remarks) => {
      try {
        return await fetchWithAuth(`/approvals/${id}/reject`, {
          method: 'POST',
          body: JSON.stringify({ remarks })
        });
      } catch (err) {
        notifyError(err, 'Rejection Workflow');
        throw err;
      }
    }
  },

  reports: {
    getAnalytics: async () => {
       try {
           return await fetchWithAuth('/analytics/trends');
       } catch (err) {
           return [];
       }
    },
    exportData: async (format, parameters = {}) => {
       try {
           // For MVP, just return a mock URL assuming backend streaming or return path
           const data = await fetchWithAuth(`/responses/export`);
           return { success: true, url: URL.createObjectURL(data) };
       } catch (err) {
           notifyError(err, 'Export');
           throw err;
       }
    }
  }
};

