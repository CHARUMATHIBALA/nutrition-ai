import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Activity, Scale, Target, Flame, Droplets, Moon, Apple, UtensilsCrossed, Dumbbell, TrendingUp, User, CheckCircle } from 'lucide-react';
import { api } from '../api/client';
import MetricCard from '../components/MetricCard';
import ProgressRing from '../components/ProgressRing';

const tipIcons = { droplet: Droplets, walk: Activity, moon: Moon, apple: Apple };

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getDashboard()
      .then((res) => setData(res.dashboard))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-slate-500">Loading dashboard...</div>;
  if (!data) return <div className="text-red-500">Failed to load dashboard</div>;

  const { user_profile, metrics, health_overview, today_meal, today_exercise, quick_tips, progress_percent, greeting, weekly_progress, weight_history, calories_consumed, profile_completion } = data;

  return (
    <div className="space-y-6">
      {/* Welcome Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Welcome, {greeting} 👋</h1>
          <p className="text-slate-500 text-sm mt-1">Here's your personalized health summary.</p>
        </div>
        <div className="flex items-center gap-2">
          <User className="w-5 h-5 text-slate-400" />
          <span className="text-sm text-slate-600">{user_profile.email}</span>
        </div>
      </div>

      {/* Profile Completion */}
      {profile_completion < 100 && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <User className="w-5 h-5 text-yellow-600" />
            <div>
              <p className="text-sm font-medium text-yellow-800">Complete your profile</p>
              <p className="text-xs text-yellow-600">Fill in your details for better recommendations</p>
            </div>
          </div>
          <div className="text-right">
            <p className="text-lg font-bold text-yellow-700">{profile_completion}%</p>
            <Link to="/profile" className="text-xs text-yellow-600 hover:underline">Complete →</Link>
          </div>
        </div>
      )}

      {/* Key Metrics */}
      <div className="grid grid-cols-5 gap-4">
        <MetricCard title="BMI" value={metrics.bmi.value} subtitle={metrics.bmi.label} icon={Activity} accent="green" />
        <MetricCard title="Current Weight" value={`${metrics.weight.value} kg`} subtitle={metrics.weight.updated} icon={Scale} accent="blue" />
        <MetricCard title="Target Weight" value={`${metrics.target_weight.value} kg`} subtitle={metrics.goal.target} icon={Target} accent="orange" />
        <MetricCard title="Daily Calories" value={`${metrics.calories.value} kcal`} subtitle={metrics.calories.label} icon={Flame} accent="purple" />
        <MetricCard title="Health Goal" value={metrics.goal.type} subtitle={metrics.goal.target} icon={Target} accent="pink" />
      </div>

      {/* Health Overview */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <h3 className="font-semibold text-slate-800 mb-4">Health Overview</h3>
        <div className="grid grid-cols-5 gap-4 text-center">
          {[
            { label: 'Disease', value: health_overview.disease },
            { label: 'Severity', value: health_overview.severity },
            { label: 'Goal', value: health_overview.goal },
            { label: 'Daily Target', value: health_overview.daily_target },
            { label: 'Activity Level', value: user_profile.activity_level },
          ].map(({ label, value }) => (
            <div key={label} className="bg-slate-50 rounded-lg p-3">
              <p className="text-xs text-slate-400">{label}</p>
              <p className="font-semibold text-slate-800 mt-1 text-sm capitalize">{value}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Calories Consumed */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-slate-800">Today's Calories</h3>
          <span className="text-sm text-slate-500">{calories_consumed.percentage}% of daily target</span>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex-1 bg-slate-100 rounded-full h-4">
            <div className="bg-gradient-to-r from-green-400 to-green-600 h-4 rounded-full transition-all" style={{ width: `${calories_consumed.percentage}%` }} />
          </div>
          <div className="flex gap-6 text-sm">
            <div>
              <p className="text-slate-400">Consumed</p>
              <p className="font-semibold text-green-600">{calories_consumed.consumed} kcal</p>
            </div>
            <div>
              <p className="text-slate-400">Remaining</p>
              <p className="font-semibold text-orange-600">{calories_consumed.remaining} kcal</p>
            </div>
          </div>
        </div>
      </div>

      {/* Today's Plans */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <div className="flex items-center gap-2 mb-3">
            <UtensilsCrossed className="w-5 h-5 text-green-500" />
            <h3 className="font-semibold text-slate-800">Today's Meal Plan</h3>
          </div>
          <img src="https://images.unsplash.com/photo-1490645935967-10de6ba17061?w=400&h=200&fit=crop" alt="meal" className="w-full h-32 object-cover rounded-lg mb-3" />
          <p className="text-sm text-slate-600">{today_meal.diet_type}</p>
          <p className="text-xs text-slate-400 mt-1">{today_meal.progress}</p>
          <div className="w-full bg-slate-100 rounded-full h-2 mt-2">
            <div className="bg-green-500 h-2 rounded-full" style={{ width: `${(today_meal.completed_count / today_meal.total_count) * 100}%` }} />
          </div>
          <Link to="/meal-plan" className="mt-3 inline-block text-sm text-green-600 font-medium hover:underline">View Meal Plan →</Link>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <div className="flex items-center gap-2 mb-3">
            <Dumbbell className="w-5 h-5 text-green-500" />
            <h3 className="font-semibold text-slate-800">Today's Exercise Plan</h3>
          </div>
          <div className="bg-green-50 rounded-lg h-32 flex items-center justify-center mb-3">
            <Dumbbell className="w-16 h-16 text-green-300" />
          </div>
          <p className="text-sm font-medium text-slate-700">{today_exercise.name}, {today_exercise.duration}</p>
          <div className="mt-2 flex items-center gap-2">
            {today_exercise.completed ? (
              <CheckCircle className="w-4 h-4 text-green-500" />
            ) : (
              <div className="w-4 h-4 border-2 border-slate-300 rounded-full" />
            )}
            <span className="text-xs text-slate-500">{today_exercise.completed ? 'Completed' : 'Not completed'}</span>
          </div>
          <Link to="/exercise" className="mt-3 inline-block text-sm text-green-600 font-medium hover:underline">View Exercise Plan →</Link>
        </div>
      </div>

      {/* Weekly Progress */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <h3 className="font-semibold text-slate-800 mb-4">Weekly Progress</h3>
        <div className="grid grid-cols-4 gap-4">
          <div className="text-center p-4 bg-slate-50 rounded-lg">
            <p className="text-3xl font-bold text-green-600">{weekly_progress.meals_completed}</p>
            <p className="text-xs text-slate-500 mt-1">Meals Completed</p>
            <p className="text-xs text-slate-400">of {weekly_progress.meals_total}</p>
          </div>
          <div className="text-center p-4 bg-slate-50 rounded-lg">
            <p className="text-3xl font-bold text-blue-600">{weekly_progress.exercises_completed}</p>
            <p className="text-xs text-slate-500 mt-1">Exercises Done</p>
            <p className="text-xs text-slate-400">of {weekly_progress.exercises_total}</p>
          </div>
          <div className="text-center p-4 bg-slate-50 rounded-lg">
            <p className="text-3xl font-bold text-orange-600">{weekly_progress.weight_loss} kg</p>
            <p className="text-xs text-slate-500 mt-1">Weight Lost</p>
            <p className="text-xs text-slate-400">this week</p>
          </div>
          <div className="text-center p-4 bg-slate-50 rounded-lg">
            <p className="text-3xl font-bold text-purple-600">{progress_percent}%</p>
            <p className="text-xs text-slate-500 mt-1">Overall Progress</p>
            <p className="text-xs text-slate-400">keep going!</p>
          </div>
        </div>
      </div>

      {/* Weight History Graph */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-slate-800">Weight History</h3>
          <div className="flex gap-4 text-sm">
            <div>
              <span className="text-slate-400">Current: </span>
              <span className="font-semibold text-slate-800">{weight_history.current} kg</span>
            </div>
            <div>
              <span className="text-slate-400">Target: </span>
              <span className="font-semibold text-green-600">{weight_history.target} kg</span>
            </div>
          </div>
        </div>
        <div className="h-40 flex items-end gap-2">
          {weight_history.history.map((weight, i) => {
            const maxWeight = Math.max(...weight_history.history);
            const minWeight = Math.min(...weight_history.history);
            const range = maxWeight - minWeight || 1;
            const height = ((weight - minWeight) / range) * 100 + 20;
            const isCurrent = i === weight_history.history.length - 1;
            return (
              <div key={i} className="flex-1 flex flex-col items-center">
                <div 
                  className={`w-full rounded-t-lg transition-all ${isCurrent ? 'bg-green-500' : 'bg-slate-300'}`}
                  style={{ height: `${height}%` }}
                />
                <p className="text-xs text-slate-400 mt-1">{weight_history.dates[i].slice(5)}</p>
              </div>
            );
          })}
        </div>
      </div>

      {/* Quick Tips & Progress Ring */}
      <div className="grid grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <h3 className="font-semibold text-slate-800 mb-4">Quick Tips</h3>
          <div className="space-y-3">
            {quick_tips.map((tip, i) => {
              const Icon = tipIcons[tip.icon] || Apple;
              return (
                <div key={i} className="flex items-start gap-3">
                  <div className="w-8 h-8 bg-green-50 rounded-lg flex items-center justify-center shrink-0">
                    <Icon className="w-4 h-4 text-green-600" />
                  </div>
                  <p className="text-sm text-slate-600">{tip.text}</p>
                </div>
              );
            })}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm text-center">
          <h3 className="font-semibold text-slate-800 mb-4">Today's Progress</h3>
          <div className="flex justify-center">
            <ProgressRing percent={progress_percent} />
          </div>
          <p className="text-sm text-slate-500 mt-3">Keep going! You're doing great today.</p>
        </div>
      </div>
    </div>
  );
}
