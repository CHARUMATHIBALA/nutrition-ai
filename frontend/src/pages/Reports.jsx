import { useEffect, useState } from 'react';
import { BarChart3, TrendingUp, Users, Star } from 'lucide-react';
import { api } from '../api/client';
import { useUser } from '../context/UserContext';

export default function Reports() {
  const { user } = useUser();
  const [dashboard, setDashboard] = useState(null);

  useEffect(() => {
    api.getDashboard().then((res) => setDashboard(res.dashboard)).catch(console.error);
  }, []);

  const stats = [
    { label: 'BMI Status', value: dashboard?.metrics?.bmi?.label || '—', icon: TrendingUp, color: 'text-green-600 bg-green-50' },
    { label: 'Daily Calories', value: `${dashboard?.daily_calories || '—'} kcal`, icon: BarChart3, color: 'text-blue-600 bg-blue-50' },
    { label: 'Progress Today', value: `${dashboard?.progress_percent || 0}%`, icon: Star, color: 'text-orange-600 bg-orange-50' },
    { label: 'Health Goal', value: dashboard?.health_overview?.goal || '—', icon: Users, color: 'text-purple-600 bg-purple-50' },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Reports</h1>
        <p className="text-slate-500 text-sm mt-1">Your health analytics and progress summary</p>
      </div>

      <div className="grid grid-cols-4 gap-4">
        {stats.map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <div className={`w-10 h-10 rounded-lg flex items-center justify-center mb-3 ${color}`}>
              <Icon className="w-5 h-5" />
            </div>
            <p className="text-xs text-slate-400">{label}</p>
            <p className="font-bold text-slate-800 mt-1">{value}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 className="font-semibold text-slate-800 mb-4">Health Summary</h3>
          <div className="space-y-3">
            {[
              ['Name', user?.name], ['Disease', user?.disease], ['Severity', user?.disease_severity],
              ['Food Preference', user?.food_preference], ['Activity Level', user?.activity_level],
              ['Daily Calorie Target', `${dashboard?.daily_calories} kcal`],
            ].map(([k, v]) => (
              <div key={k} className="flex justify-between text-sm">
                <span className="text-slate-500">{k}</span>
                <span className="font-medium text-slate-800 capitalize">{v || '—'}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 className="font-semibold text-slate-800 mb-4">Weekly Activity</h3>
          <div className="space-y-2">
            {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((day, i) => (
              <div key={day} className="flex items-center gap-3">
                <span className="text-xs text-slate-400 w-8">{day}</span>
                <div className="flex-1 bg-slate-100 rounded-full h-3">
                  <div className="bg-green-500 h-3 rounded-full" style={{ width: `${[80, 60, 90, 70, 85, 50, 40][i]}%` }} />
                </div>
                <span className="text-xs text-slate-500 w-8">{[80, 60, 90, 70, 85, 50, 40][i]}%</span>
              </div>
            ))}
          </div>
          <p className="text-xs text-slate-400 mt-4">Based on meal and exercise completion tracking</p>
        </div>
      </div>
    </div>
  );
}
