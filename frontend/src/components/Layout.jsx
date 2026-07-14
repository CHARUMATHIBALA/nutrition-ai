import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  Home, User, UtensilsCrossed, Dumbbell, Scale, Target,
  LogOut, Heart,
} from 'lucide-react';
import { useUser } from '../context/UserContext';

const navItems = [
  { to: '/dashboard', icon: Home, label: 'Dashboard' },
  { to: '/meal-plan', icon: UtensilsCrossed, label: 'Meal Plan' },
  { to: '/exercise', icon: Dumbbell, label: 'Exercise Plan' },
  { to: '/weight', icon: Scale, label: 'Weight Tracker' },
  { to: '/goals', icon: Target, label: 'Progress' },
  { to: '/profile', icon: User, label: 'Profile' },
];

export default function Layout() {
  const { logout } = useUser();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  return (
    <div className="flex min-h-screen bg-slate-50">
      <aside className="w-56 bg-white border-r border-slate-200 flex flex-col fixed h-full z-10">
        <div className="p-5 flex items-center gap-2 border-b border-slate-100">
          <div className="w-8 h-8 bg-green-500 rounded-lg flex items-center justify-center">
            <Heart className="w-5 h-5 text-white" fill="white" />
          </div>
          <span className="font-bold text-lg text-slate-800">HealthMate</span>
        </div>
        <nav className="flex-1 p-3 space-y-1">
          {navItems.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-green-50 text-green-700 border-l-4 border-green-500 -ml-0.5 pl-2.5'
                    : 'text-slate-600 hover:bg-slate-50'
                }`
              }
            >
              <Icon className="w-5 h-5" />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="p-3 border-t border-slate-100">
          <button
            onClick={handleLogout}
            className="flex items-center gap-3 px-3 py-2.5 w-full rounded-lg text-sm text-slate-600 hover:bg-red-50 hover:text-red-600 transition-colors"
          >
            <LogOut className="w-5 h-5" />
            Logout
          </button>
        </div>
      </aside>
      <main className="flex-1 ml-56 p-6">
        <Outlet />
      </main>
    </div>
  );
}
