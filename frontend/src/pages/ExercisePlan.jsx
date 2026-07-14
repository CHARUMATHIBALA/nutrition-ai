import { useEffect, useState } from 'react';
import { CheckCircle2, Circle, Flame, Droplets, Heart, Clock } from 'lucide-react';
import { api } from '../api/client';

const guidelineIcons = { flame: Flame, droplet: Droplets, heart: Heart, clock: Clock };

export default function ExercisePlan() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [completing, setCompleting] = useState(false);

  const load = () => {
    setLoading(true);
    api.getWeeklyExercise()
      .then(setData)
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => { load(); }, []);

  const markTodayComplete = async () => {
    setCompleting(true);
    try {
      const today = new Date().getDay();
      const dayNum = today === 0 ? 7 : today;
      await api.completeExercise(dayNum);
      load();
    } finally { setCompleting(false); }
  };

  if (loading) return <div className="text-slate-500">Loading exercise plan...</div>;
  if (!data?.success) return <div className="text-red-500">Failed to load exercise plan</div>;

  const { today, week_plan, disease, severity, goal, guidelines } = data;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Exercise Plan</h1>
        <p className="text-slate-500 text-sm mt-1">
          Based on {disease?.replace('_', ' ')} ({severity}) — {goal} Goal
        </p>
      </div>

      <div className="grid grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h2 className="font-semibold text-slate-800 mb-4">Today's Recommendation</h2>
          <div className="bg-green-50 rounded-xl h-48 flex items-center justify-center mb-4">
            <div className="text-center">
              <div className="text-6xl mb-2">🚶</div>
              <p className="font-bold text-slate-800 text-lg">{today.exercise_name}</p>
              <p className="text-slate-500 text-sm">{today.duration}</p>
            </div>
          </div>
          <ul className="space-y-2 mb-5">
            <li className="text-sm text-slate-600 flex items-center gap-2">
              <span className="w-1.5 h-1.5 bg-green-500 rounded-full" />
              Burns ~{today.calories_burned_per_session || 180} kcal
            </li>
            <li className="text-sm text-slate-600 flex items-center gap-2">
              <span className="w-1.5 h-1.5 bg-green-500 rounded-full" />
              Helps control blood sugar levels
            </li>
            <li className="text-sm text-slate-600 flex items-center gap-2">
              <span className="w-1.5 h-1.5 bg-green-500 rounded-full" />
              Supports weight management goals
            </li>
          </ul>
          {today.precautions && (
            <p className="text-xs text-amber-600 bg-amber-50 p-2 rounded-lg mb-4">{today.precautions}</p>
          )}
          <button
            onClick={markTodayComplete}
            disabled={completing}
            className="w-full py-2.5 bg-green-500 text-white rounded-lg text-sm font-medium hover:bg-green-600 disabled:opacity-50"
          >
            {completing ? 'Saving...' : 'Mark as Completed'}
          </button>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h2 className="font-semibold text-slate-800 mb-4">Weekly Exercise Plan</h2>
          <table className="w-full text-sm">
            <thead>
              <tr className="text-slate-400 text-xs border-b border-slate-100">
                <th className="text-left pb-2 font-medium">Day</th>
                <th className="text-left pb-2 font-medium">Exercise</th>
                <th className="text-left pb-2 font-medium">Duration</th>
                <th className="text-center pb-2 font-medium">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-50">
              {week_plan.map((row) => (
                <tr key={row.day} className="text-slate-700">
                  <td className="py-3 font-medium">{row.label}</td>
                  <td className="py-3">{row.exercise}</td>
                  <td className="py-3 text-slate-500">{row.duration}</td>
                  <td className="py-3 text-center">
                    {row.completed
                      ? <CheckCircle2 className="w-5 h-5 text-green-500 mx-auto" />
                      : <Circle className="w-5 h-5 text-slate-300 mx-auto" />}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div>
        <h2 className="font-semibold text-slate-800 mb-4">Exercise Guidelines</h2>
        <div className="grid grid-cols-4 gap-4">
          {guidelines.map((g, i) => {
            const Icon = guidelineIcons[g.icon] || Flame;
            return (
              <div key={i} className="bg-white rounded-xl border border-slate-200 p-4 text-center shadow-sm">
                <div className="w-10 h-10 bg-green-50 rounded-lg flex items-center justify-center mx-auto mb-2">
                  <Icon className="w-5 h-5 text-green-600" />
                </div>
                <p className="text-xs text-slate-600">{g.text}</p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
