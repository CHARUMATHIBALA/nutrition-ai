import { useEffect, useState } from 'react';
import { Plus, Target } from 'lucide-react';
import { api } from '../api/client';

export default function Goals() {
  const [goals, setGoals] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ goal_type: 'weight_loss', target_value: 5, current_value: 0, unit: 'kg', deadline: '' });

  const load = () => api.getGoals().then((res) => setGoals(res.goals)).catch(console.error);
  useEffect(() => { load(); }, []);

  const create = async (e) => {
    e.preventDefault();
    await api.createGoal(form);
    setShowForm(false);
    load();
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Goals</h1>
          <p className="text-slate-500 text-sm mt-1">Set and track your health goals</p>
        </div>
        <button onClick={() => setShowForm(!showForm)} className="flex items-center gap-2 px-4 py-2 bg-green-500 text-white text-sm rounded-lg hover:bg-green-600">
          <Plus className="w-4 h-4" /> New Goal
        </button>
      </div>

      {showForm && (
        <form onSubmit={create} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm grid grid-cols-2 gap-4">
          <div>
            <label className="text-sm text-slate-600">Goal Type</label>
            <select className="w-full mt-1 border border-slate-200 rounded-lg px-3 py-2 text-sm" value={form.goal_type} onChange={(e) => setForm({ ...form, goal_type: e.target.value })}>
              <option value="weight_loss">Weight Loss</option>
              <option value="weight_gain">Weight Gain</option>
              <option value="exercise">Exercise</option>
              <option value="nutrition">Nutrition</option>
            </select>
          </div>
          <div>
            <label className="text-sm text-slate-600">Target Value</label>
            <input type="number" className="w-full mt-1 border border-slate-200 rounded-lg px-3 py-2 text-sm" value={form.target_value} onChange={(e) => setForm({ ...form, target_value: e.target.value })} />
          </div>
          <div>
            <label className="text-sm text-slate-600">Current Value</label>
            <input type="number" className="w-full mt-1 border border-slate-200 rounded-lg px-3 py-2 text-sm" value={form.current_value} onChange={(e) => setForm({ ...form, current_value: e.target.value })} />
          </div>
          <div>
            <label className="text-sm text-slate-600">Deadline</label>
            <input type="date" className="w-full mt-1 border border-slate-200 rounded-lg px-3 py-2 text-sm" value={form.deadline} onChange={(e) => setForm({ ...form, deadline: e.target.value })} />
          </div>
          <button type="submit" className="col-span-2 py-2 bg-green-500 text-white rounded-lg text-sm hover:bg-green-600">Create Goal</button>
        </form>
      )}

      <div className="space-y-4">
        {goals.length === 0 ? (
          <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-slate-400">
            <Target className="w-12 h-12 mx-auto mb-3 text-slate-200" />
            <p>No goals yet. Create your first health goal!</p>
          </div>
        ) : goals.map((g) => (
          <div key={g.id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <div className="flex justify-between items-start mb-3">
              <div>
                <h3 className="font-semibold text-slate-800 capitalize">{g.goal_type?.replace('_', ' ')}</h3>
                <p className="text-xs text-slate-400">Deadline: {g.deadline || 'Not set'}</p>
              </div>
              <span className={`text-xs px-2 py-1 rounded-full ${g.status === 'active' ? 'bg-green-50 text-green-700' : 'bg-slate-100 text-slate-500'}`}>
                {g.status}
              </span>
            </div>
            <div className="flex justify-between text-sm text-slate-600 mb-2">
              <span>{g.current_value} / {g.target_value} {g.unit}</span>
              <span className="font-medium text-green-600">{Math.round(g.progress)}%</span>
            </div>
            <div className="w-full bg-slate-100 rounded-full h-2">
              <div className="bg-green-500 h-2 rounded-full" style={{ width: `${Math.min(100, g.progress)}%` }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
