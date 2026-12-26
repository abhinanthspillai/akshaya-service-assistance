import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { LanguageProvider } from './contexts/LanguageContext';
import { AuthContainer } from './pages/auth/AuthContainer';
import { ForgotPassword } from './pages/auth/ForgotPassword';
import { AppLayout } from './components/layout/AppLayout';
import { ServiceCatalogue } from './pages/citizen/ServiceCatalogue';
import { ServiceDetail } from './pages/citizen/ServiceDetail';
import { MyRequests } from './pages/citizen/MyRequests';
import { RequestDetail } from './pages/citizen/RequestDetail';
import { Dashboard } from './pages/citizen/Dashboard';
import { NewRequest } from './pages/citizen/NewRequest';
import { Notifications } from './pages/citizen/Notifications';
import { Support } from './pages/citizen/Support';
import { TicketDetail } from './pages/citizen/TicketDetail';
import { Profile } from './pages/citizen/Profile';
import { FamilyVault } from './pages/citizen/FamilyVault';
import { SchemeDirectory } from './pages/citizen/SchemeDirectory';
import { SchemesAdmin } from './pages/admin/SchemesAdmin';
import { PublicTrackPage } from './pages/public/PublicTrackPage';
import { PublicVerifyPage } from './pages/public/PublicVerifyPage';
import { EmployeeDashboard } from './pages/employee/EmployeeDashboard';
import { EmployeeRequests } from './pages/employee/EmployeeRequests';
import { RequestWorkspace } from './pages/employee/RequestWorkspace';
import { Escalations } from './pages/admin/Escalations';
import { CentreAdminDashboard } from './pages/admin/CentreAdminDashboard';
import { CentreEmployees } from './pages/admin/CentreEmployees';
import { CentreQueue } from './pages/admin/CentreQueue';
import { SupportAdmin } from './pages/admin/SupportAdmin';
import { AuditLogs } from './pages/admin/AuditLogs';
import { SysAdminDashboard } from './pages/admin/SysAdminDashboard';
import { CentresManagement } from './pages/admin/CentresManagement';
import { ServiceManagement } from './pages/admin/ServiceManagement';
import { PendingApproval } from './pages/auth/PendingApproval';
import { LandingPage } from './pages/LandingPage';
import { ServerWakeBanner } from './components/common/ServerWakeBanner';
import { AboutPage } from './pages/AboutPage';
import { Loader2 } from 'lucide-react';


type UserRole = 'citizen' | 'centre_employee' | 'centre_administrator' | 'system_administrator';

export function getRoleLandingPage(role: string): string {
 switch (role) {
 case 'citizen':
 return '/dashboard';
 case 'centre_employee':
 return '/queue';
 case 'centre_administrator':
 return '/admin/dashboard';
 case 'system_administrator':
 return '/sysadmin/dashboard';
 default:
 return '/dashboard';
 }
}

function ProtectedRoute({ children, allowedRoles }: { children: React.ReactNode, allowedRoles?: UserRole[] }) {
 const { user, isLoading } = useAuth();

 if (isLoading) {
 return (
 <div className="h-screen w-screen flex items-center justify-center bg-mono-50">
 <Loader2 className="animate-spin text-mono-text" size={40} />
 </div>
 );
 }

 if (!user) {
 return <Navigate to="/login" replace />;
 }

 if (user.role === 'centre_employee' && user.approval_status === 'PENDING_APPROVAL') {
 return <PendingApproval />;
 }

 if (allowedRoles && !allowedRoles.includes(user.role as UserRole)) {
 return <Navigate to={getRoleLandingPage(user.role)} replace />;
 }

 return <AppLayout>{children}</AppLayout>;
}

function RootRedirect() {
  const { user, isLoading } = useAuth();
  
  if (isLoading) {
    return (
      <div className="h-screen w-screen flex items-center justify-center bg-mono-50">
        <Loader2 className="animate-spin text-mono-text" size={40} />
      </div>
    );
  }

  if (!user) {
    return <LandingPage />;
  }

  if (user.role === 'centre_employee' && user.approval_status === 'PENDING_APPROVAL') {
    return <PendingApproval />;
  }

  return <Navigate to={getRoleLandingPage(user.role)} replace />;
}


function PublicOnlyRoute({ children }: { children: React.ReactNode }) {
 const { user, isLoading } = useAuth();
 
 if (isLoading) {
 return (
 <div className="h-screen w-screen flex items-center justify-center bg-mono-50">
 <Loader2 className="animate-spin text-mono-text" size={40} />
 </div>
 );
 }

 if (user) {
 return <Navigate to={getRoleLandingPage(user.role)} replace />;
 }

 return <>{children}</>;
}

export default function App() {
 return (
  <LanguageProvider>
    <ServerWakeBanner />
    <AuthProvider>
 <BrowserRouter>
 <Routes>
 <Route path="/login" element={<PublicOnlyRoute><AuthContainer /></PublicOnlyRoute>} />
 <Route path="/register" element={<PublicOnlyRoute><AuthContainer /></PublicOnlyRoute>} />
 <Route path="/forgot-password" element={<PublicOnlyRoute><ForgotPassword /></PublicOnlyRoute>} />

 <Route path="/" element={<RootRedirect />} />
 <Route path="/about" element={<AboutPage />} />
 <Route path="/track" element={<PublicTrackPage />} />
 <Route path="/track/:code" element={<PublicTrackPage />} />
 <Route path="/verify" element={<PublicVerifyPage />} />
 <Route path="/verify/:code" element={<PublicVerifyPage />} />
 
 {/* Citizen Routes */}
 <Route path="/dashboard" element={<ProtectedRoute allowedRoles={['citizen']}><Dashboard /></ProtectedRoute>} />
 <Route path="/services" element={<ProtectedRoute allowedRoles={['citizen']}><ServiceCatalogue /></ProtectedRoute>} />
 <Route path="/services/:id" element={<ProtectedRoute allowedRoles={['citizen']}><ServiceDetail /></ProtectedRoute>} />
 <Route path="/services/:id/request" element={<ProtectedRoute allowedRoles={['citizen']}><NewRequest /></ProtectedRoute>} />
 <Route path="/requests" element={<ProtectedRoute allowedRoles={['citizen']}><MyRequests /></ProtectedRoute>} />
 <Route path="/requests/:id" element={<ProtectedRoute allowedRoles={['citizen']}><RequestDetail /></ProtectedRoute>} />
 <Route path="/vault" element={<ProtectedRoute allowedRoles={['citizen']}><FamilyVault /></ProtectedRoute>} />
 <Route path="/schemes" element={<ProtectedRoute allowedRoles={['citizen']}><SchemeDirectory /></ProtectedRoute>} />
 <Route path="/notifications" element={<ProtectedRoute allowedRoles={['citizen', 'centre_employee']}><Notifications /></ProtectedRoute>} />
 <Route path="/support" element={<ProtectedRoute allowedRoles={['citizen', 'centre_employee']}><Support /></ProtectedRoute>} />
 <Route path="/support/:id" element={<ProtectedRoute allowedRoles={['citizen', 'centre_employee']}><TicketDetail /></ProtectedRoute>} />
 <Route path="/profile" element={<ProtectedRoute allowedRoles={['citizen', 'centre_employee', 'centre_administrator', 'system_administrator']}><Profile /></ProtectedRoute>} />

 {/* Employee Routes */}
 <Route path="/queue" element={<ProtectedRoute allowedRoles={['centre_employee', 'centre_administrator']}><EmployeeDashboard /></ProtectedRoute>} />
 <Route path="/employee/requests" element={<ProtectedRoute allowedRoles={['centre_employee']}><EmployeeRequests /></ProtectedRoute>} />
 <Route path="/employee/requests/:id" element={<ProtectedRoute allowedRoles={['centre_employee']}><RequestWorkspace /></ProtectedRoute>} />

 {/* Centre Admin Routes */}
 <Route path="/admin/dashboard" element={<ProtectedRoute allowedRoles={['centre_administrator']}><CentreAdminDashboard /></ProtectedRoute>} />
 <Route path="/admin/queue" element={<ProtectedRoute allowedRoles={['centre_administrator']}><CentreQueue /></ProtectedRoute>} />
 <Route path="/admin/employees" element={<ProtectedRoute allowedRoles={['centre_administrator', 'system_administrator']}><CentreEmployees /></ProtectedRoute>} />
 <Route path="/admin/escalations" element={<ProtectedRoute allowedRoles={['centre_administrator']}><Escalations /></ProtectedRoute>} />
 <Route path="/admin/support" element={<ProtectedRoute allowedRoles={['centre_administrator', 'system_administrator']}><SupportAdmin /></ProtectedRoute>} />
 <Route path="/admin/audit" element={<ProtectedRoute allowedRoles={['centre_administrator', 'system_administrator']}><AuditLogs /></ProtectedRoute>} />
 <Route path="/sysadmin/dashboard" element={<ProtectedRoute allowedRoles={['system_administrator']}><SysAdminDashboard /></ProtectedRoute>} />
 <Route path="/sysadmin/centres" element={<ProtectedRoute allowedRoles={['system_administrator']}><CentresManagement /></ProtectedRoute>} />
 <Route path="/sysadmin/services" element={<ProtectedRoute allowedRoles={['system_administrator']}><ServiceManagement /></ProtectedRoute>} />
 <Route path="/sysadmin/schemes" element={<ProtectedRoute allowedRoles={['system_administrator']}><SchemesAdmin /></ProtectedRoute>} />
 <Route path="/sysadmin/support" element={<ProtectedRoute allowedRoles={['system_administrator', 'centre_administrator']}><SupportAdmin /></ProtectedRoute>} />
 <Route path="/sysadmin/audit" element={<ProtectedRoute allowedRoles={['system_administrator', 'centre_administrator']}><AuditLogs /></ProtectedRoute>} />
 </Routes>
 </BrowserRouter>
 </AuthProvider>
 </LanguageProvider>
 );
}
