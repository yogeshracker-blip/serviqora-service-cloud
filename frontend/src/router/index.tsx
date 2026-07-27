import { createBrowserRouter } from 'react-router-dom'
import ProtectedRoute from '@/components/auth/ProtectedRoute'
import AppLayout from '@/layouts/AppLayout'
import PublicLayout from '@/layouts/PublicLayout'
import LoginPage from '@/pages/auth/LoginPage'
import RegisterPage from '@/pages/auth/RegisterPage'
import DashboardPage from '@/pages/dashboard/DashboardPage'
import ModulesPage from '@/pages/modules/ModulesPage'
import PortalPage from '@/pages/portal/PortalPage'
import ServiceProjectDetailPage from '@/pages/projects/ServiceProjectDetailPage'
import ServiceProjectsPage from '@/pages/projects/ServiceProjectsPage'
import RequestDetailPage from '@/pages/requests/RequestDetailPage'
import RequestsPage from '@/pages/requests/RequestsPage'
import PeoplePage from '@/pages/settings/PeoplePage'

export const router = createBrowserRouter([
  { element: <PublicLayout />, children: [
    { path: '/login', element: <LoginPage /> },
    { path: '/register', element: <RegisterPage /> },
  ] },
  { element: <ProtectedRoute><AppLayout /></ProtectedRoute>, children: [
    { index: true, element: <DashboardPage /> },
    { path: '/portal', element: <PortalPage /> },
    { path: '/requests', element: <RequestsPage /> },
    { path: '/requests/:requestId', element: <RequestDetailPage /> },
    { path: '/service-projects', element: <ServiceProjectsPage /> },
    { path: '/service-projects/:projectId', element: <ServiceProjectDetailPage /> },
    { path: '/modules', element: <ModulesPage /> },
    { path: '/settings/people', element: <PeoplePage /> },
  ] },
])
