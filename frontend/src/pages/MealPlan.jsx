import { useEffect, useState } from 'react';
import { RefreshCw } from 'lucide-react';
import { api } from '../api/client';
import { useUser } from '../context/UserContext';
import MealCard from '../components/MealCard';

function formatLabel(value, fallback = '') {
  if (!value) return fallback;
  return String(value)
    .split('_')
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(' ');
}

export default function MealPlan() {
  const { user } = useUser();
  const [plan, setPlan] = useState(null);
  const [activeDay, setActiveDay] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadPlan = async () => {
    setLoading(true);
    setError('');
    const params = {};
    if (user?.goal_type) {
      params.goal = user.goal_type;
    }
    try {
      const res = await api.getMealPlan(params);
      if (!res?.success || !res?.plan) {
        throw new Error(res?.error || 'Meal plan data is unavailable');
      }
      setPlan(res.plan);
      setActiveDay(res.plan.days?.[0]?.day || 1);
    } catch (err) {
      console.error(err);
      setPlan(null);
      setError(err.message || 'Failed to load meal plan');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadPlan(); }, [user?.goal_type]);

  const currentDay = plan?.days?.find((d) => d.day === activeDay);

  const toggleMeal = async (meal) => {
    try {
      await api.completeMeal(activeDay, meal.type);
      setPlan((p) => ({
        ...p,
        days: p.days.map((d) =>
          d.day === activeDay
            ? { ...d, meals: d.meals.map((m) => m.type === meal.type ? { ...m, completed: !m.completed } : m) }
            : d
        ),
      }));
    } catch (e) { console.error(e); }
  };

  if (loading) return <div className="text-slate-500">Generating your meal plan...</div>;
  if (!plan) return <div className="text-red-500">{error || 'Failed to load meal plan'}</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">7-Day Meal Plan</h1>
          <p className="text-slate-500 text-sm mt-1">
            {formatLabel(plan.disease)} ({plan.severity}) · {formatLabel(plan.goal, 'Weight Loss')} · {plan.daily_calories} kcal/day
          </p>
        </div>
        <button onClick={loadPlan} className="flex items-center gap-2 px-4 py-2 bg-green-500 text-white text-sm rounded-lg hover:bg-green-600">
          <RefreshCw className="w-4 h-4" /> Regenerate Plan
        </button>
      </div>

      {plan.macro_targets && (
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <h3 className="font-semibold text-slate-800 mb-4">Macro Targets</h3>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center">
              <p className="text-2xl font-bold text-green-600">{plan.macro_targets.protein.grams}g</p>
              <p className="text-xs text-slate-500">Protein ({plan.macro_targets.protein.percentage}%)</p>
              <p className="text-xs text-slate-400">{plan.macro_targets.protein.calories} kcal</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-blue-600">{plan.macro_targets.carbohydrates.grams}g</p>
              <p className="text-xs text-slate-500">Carbs ({plan.macro_targets.carbohydrates.percentage}%)</p>
              <p className="text-xs text-slate-400">{plan.macro_targets.carbohydrates.calories} kcal</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-orange-600">{plan.macro_targets.fat.grams}g</p>
              <p className="text-xs text-slate-500">Fat ({plan.macro_targets.fat.percentage}%)</p>
              <p className="text-xs text-slate-400">{plan.macro_targets.fat.calories} kcal</p>
            </div>
          </div>
        </div>
      )}

      <div className="flex gap-2 border-b border-slate-200 pb-0">
        {plan.days.map((d) => (
          <button
            key={d.day}
            onClick={() => setActiveDay(d.day)}
            className={`px-4 py-2 text-sm font-medium rounded-t-lg transition-colors ${
              activeDay === d.day
                ? 'bg-green-500 text-white'
                : 'text-slate-500 hover:text-slate-700 hover:bg-slate-100'
            }`}
          >
            Day {d.day}
          </button>
        ))}
      </div>

      {currentDay && (
        <>
          <div className="grid grid-cols-5 gap-4">
            {currentDay.meals.map((meal) => (
              <MealCard key={meal.type} meal={meal} onToggle={toggleMeal} />
            ))}
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-slate-600">
                Total Calories: <strong>{currentDay.total_calories} kcal</strong> / {currentDay.target_calories} kcal
              </span>
              <span className="text-sm font-medium text-green-600">{currentDay.calorie_percent}%</span>
            </div>
            <div className="w-full bg-slate-100 rounded-full h-3">
              <div className="bg-green-500 h-3 rounded-full transition-all" style={{ width: `${currentDay.calorie_percent}%` }} />
            </div>
          </div>

          <div className="bg-green-50 border border-green-200 rounded-xl p-4 text-sm text-green-800">
            <strong>Health Benefits:</strong> {plan.benefit_note}
          </div>
        </>
      )}
    </div>
  );
}
