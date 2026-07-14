import { useEffect, useState } from 'react';
import { Plus } from 'lucide-react';
import { api } from '../api/client';
import { useUser } from '../context/UserContext';

export default function WeightTracking() {
  const { user, refreshUser } = useUser();
  const [history, setHistory] = useState([]);
  const [newWeight, setNewWeight] = useState('');
  const [loading, setLoading] = useState(true);

  const load = () => {
    api.getWeightHistory()
      .then((res) => setHistory(res.history))
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => { load(); }, []);

  const addWeight = async (e) => {
    e.preventDefault();
    if (!newWeight) return;
    await api.addWeight(newWeight);
    setNewWeight('');
    load();
    refreshUser();
  };

  const maxWeight = Math.max(...history.map((h) => h.weight), user?.weight || 0);
  const minWeight = Math.min(...history.map((h) => h.weight), user?.weight || 0);

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Weight Tracking</h1>
        <p className="text-slate-500 text-sm mt-1">Monitor your weight progress over time</p>
      </div>

      <div className="grid grid-cols-3 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm text-center">
          <p className="text-xs text-slate-400">Current Weight</p>
          <p className="text-3xl font-bold text-slate-800 mt-1">{user?.weight} kg</p>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm text-center">
          <p className="text-xs text-slate-400">BMI</p>
          <p className="text-3xl font-bold text-slate-800 mt-1">{user?.bmi}</p>
          <p className="text-xs text-green-600">{user?.bmi_category}</p>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm text-center">
          <p className="text-xs text-slate-400">Target Loss</p>
          <p className="text-3xl font-bold text-slate-800 mt-1">-{user?.target_weight_loss || 5} kg</p>
        </div>
      </div>

      <form onSubmit={addWeight} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex gap-3">
        <input
          type="number" step="0.1" placeholder="Enter weight (kg)"
          value={newWeight} onChange={(e) => setNewWeight(e.target.value)}
          className="flex-1 border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-green-400"
        />
        <button type="submit" className="flex items-center gap-2 px-4 py-2 bg-green-500 text-white text-sm rounded-lg hover:bg-green-600">
          <Plus className="w-4 h-4" /> Record Weight
        </button>
      </form>

      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <h3 className="font-semibold text-slate-800 mb-4">Weight History</h3>
        {loading ? <p className="text-slate-400 text-sm">Loading...</p> : (
          history.length === 0 ? <p className="text-slate-400 text-sm">No records yet</p> : (
            <div className="space-y-2">
              {history.map((entry, i) => {
                const pct = maxWeight > minWeight
                  ? ((entry.weight - minWeight) / (maxWeight - minWeight)) * 100
                  : 50;
                return (
                  <div key={i} className="flex items-center gap-4">
                    <span className="text-xs text-slate-400 w-28 shrink-0">
                      {entry.recorded_at?.split(' ')[0] || 'Today'}
                    </span>
                    <div className="flex-1 bg-slate-100 rounded-full h-2">
                      <div className="bg-green-500 h-2 rounded-full" style={{ width: `${pct}%` }} />
                    </div>
                    <span className="text-sm font-medium text-slate-700 w-16 text-right">{entry.weight} kg</span>
                  </div>
                );
              })}
            </div>
          )
        )}
      </div>
    </div>
  );
}
