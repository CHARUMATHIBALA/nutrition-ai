import { Routes, Route, Navigate } from 'react-router-dom';
import { useUser } from './context/UserContext';
import Landing from './pages/Landing';
import Login from './pages/Login';
import Onboarding from './pages/Onboarding';
import Dashboard from './pages/Dashboard';
import MealPlan from './pages/MealPlan';
import ExercisePlan from './pages/ExercisePlan';
import Profile from './pages/Profile';
import WeightTracking from './pages/WeightTracking';
import Goals from './pages/Goals';
import Reports from './pages/Reports';
import Settings from './pages/Settings';
import Layout from './components/Layout';

function ProtectedRoute({ children }) {
  const { user, loading } = useUser();
  if (loading) return <div className="flex items-center justify-center min-h-screen text-gray-500">Loading...</div>;
  if (!user?.profile_complete) return <Navigate to="/login" replace />;
  return children;
}

export default function App() {
  const { user, loading } = useUser();

  if (loading) {
    return <div className="flex items-center justify-center min-h-screen text-gray-500">Loading HealthMate...</div>;
  }

  return (
    <Routes>
      {/* Public routes */}
      <Route path="/" element={user?.profile_complete ? <Navigate to="/dashboard" replace /> : <Landing />} />
      <Route path="/login" element={user?.profile_complete ? <Navigate to="/dashboard" replace /> : <Login />} />
      <Route path="/onboarding" element={user?.profile_complete ? <Navigate to="/dashboard" replace /> : <Onboarding />} />
      
      {/* Protected routes */}
      <Route element={<ProtectedRoute><Layout /></ProtectedRoute>}>
        <Route path="dashboard" element={<Dashboard />} />
        <Route path="meal-plan" element={<MealPlan />} />
        <Route path="exercise" element={<ExercisePlan />} />
        <Route path="profile" element={<Profile />} />
        <Route path="weight" element={<WeightTracking />} />
        <Route path="goals" element={<Goals />} />
        <Route path="reports" element={<Reports />} />
        <Route path="settings" element={<Settings />} />
      </Route>
      
      {/* Catch all */}
      <Route path="*" element={<Navigate to={user?.profile_complete ? '/dashboard' : '/'} replace />} />
    </Routes>
  );
}
