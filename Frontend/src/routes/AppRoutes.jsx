import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import ProtectedRoute from './ProtectedRoute';
import DashboardLayout from '../layouts/DashboardLayout';
import LoginPage from '../pages/LoginPage';
import { useAuth } from '../context/AuthContext';

// Dashboards
import SuperAdminDashboard from '../pages/SuperAdminDashboard';
import SurveyorDashboard from '../pages/SurveyorDashboard';
import AdminADashboard from '../pages/AdminADashboard';
import AdminBDashboard from '../pages/AdminBDashboard';
import SupervisorDashboard from '../pages/SupervisorDashboard';

// Shared / Newly Populated Pages
import MasterDataPage from '../pages/MasterDataPage';
import UserManagementPage from '../pages/UserManagementPage';
import SurveyMonitoringPage from '../pages/SurveyMonitoringPage';
import RegionalMonitoringPage from '../pages/RegionalMonitoringPage';
import ApprovalPanelPage from '../pages/ApprovalPanelPage';
import ValidationQueuePage from '../pages/ValidationQueuePage';
import GisMapViewPage from '../pages/GisMapViewPage';

// Admin components
import AdminReports from '../pages/AdminReports';
import AdminSurveyAllocation from '../pages/AdminSurveyAllocation';
import AdminBSurveyAllotment from '../pages/AdminBSurveyAllotment';
import AdminBSurveyorMonitoring from '../pages/AdminBSurveyorMonitoring';

// Surveyor component
import DraftResponses from '../pages/DraftResponses';
import FillSurvey from '../pages/FillSurvey';

const AppRoutes = () => {
  const { isAuthenticated, user } = useAuth();

  const getDashboardRoute = (role) => {
    switch (role) {
      case 'Super Admin': return '/super-admin/dashboard';
      case 'Admin A': return '/admin-a/dashboard';
      case 'Admin B': return '/admin-b/dashboard';
      case 'Supervisor': return '/supervisor/dashboard';
      case 'Surveyor': return '/surveyor/dashboard';
      default: return '/login';
    }
  };

  return (
    <Routes>
      <Route path="/" element={isAuthenticated ? <Navigate to={getDashboardRoute(user?.role)} replace /> : <Navigate to="/login" replace />} />
      <Route path="/login" element={<LoginPage />} />
      
      <Route element={<ProtectedRoute />}>
        {/* Super Admin Routes */}
        <Route path="/super-admin" element={<DashboardLayout />}>
          <Route path="dashboard" element={<SuperAdminDashboard />} />
          <Route path="*" element={<Navigate to="/super-admin/dashboard" replace />} />
        </Route>

        {/* Admin A Routes */}
        <Route path="/admin-a" element={<DashboardLayout />}>
          <Route path="dashboard" element={<AdminADashboard />} />
          <Route path="regional-management" element={<RegionalMonitoringPage />} />
          <Route path="group-management" element={<MasterDataPage />} />
          <Route path="survey-allocation" element={<AdminSurveyAllocation />} />
          <Route path="monitoring-panel" element={<SurveyMonitoringPage />} />
          <Route path="reports" element={<AdminReports />} />
          <Route path="gis-map" element={<GisMapViewPage />} />
        </Route>

        {/* Admin B Routes */}
        <Route path="/admin-b" element={<DashboardLayout />}>
          <Route path="dashboard" element={<AdminBDashboard />} />
          <Route path="survey-allotment" element={<AdminBSurveyAllotment />} />
          <Route path="submission-monitoring" element={<AdminBSurveyorMonitoring />} />
          <Route path="approval-panel" element={<ApprovalPanelPage />} />
          <Route path="reports" element={<AdminReports />} />
          <Route path="gis-map" element={<GisMapViewPage />} />
        </Route>

        {/* Supervisor Routes */}
        <Route path="/supervisor" element={<DashboardLayout />}>
          <Route path="dashboard" element={<SupervisorDashboard />} />
          <Route path="allocation" element={<AdminSurveyAllocation />} />
          <Route path="monitoring" element={<SurveyMonitoringPage />} />
          <Route path="validation" element={<ValidationQueuePage />} />
          <Route path="gis-map" element={<GisMapViewPage />} />
        </Route>

        {/* Surveyor Routes */}
        <Route path="/surveyor" element={<DashboardLayout />}>
          <Route path="dashboard" element={<SurveyorDashboard />} />
          <Route path="assigned-surveys" element={<AdminBSurveyAllotment />} />
          <Route path="fill-survey" element={<FillSurvey />} />
          <Route path="draft-responses" element={<DraftResponses />} />
          <Route path="submission-history" element={<SurveyMonitoringPage />} />
          <Route path="rejected-surveys" element={<ValidationQueuePage />} />
          <Route path="profile-settings" element={<MasterDataPage />} />
        </Route>
        
        {/* Global base routes linked directly from the sidebar */}
        <Route element={<DashboardLayout />}>
           <Route path="/user-management" element={<UserManagementPage />} />
           <Route path="/role-management" element={<MasterDataPage />} />
           <Route path="/master-data" element={<MasterDataPage />} />
           <Route path="/system-configuration" element={<MasterDataPage />} />
           <Route path="/survey-monitoring" element={<SurveyMonitoringPage />} />
           <Route path="/regional-monitoring" element={<RegionalMonitoringPage />} />
           <Route path="/approval-panel" element={<ApprovalPanelPage />} />
           <Route path="/validation-queue" element={<ValidationQueuePage />} />
           <Route path="/reports" element={<AdminReports />} />
           <Route path="/gis-map" element={<GisMapViewPage />} />
           <Route path="/gis-map-view" element={<GisMapViewPage />} />
        </Route>
      </Route>
    </Routes>
  );
};

export default AppRoutes;
