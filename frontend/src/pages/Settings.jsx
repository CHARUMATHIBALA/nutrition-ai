import { useState } from 'react';
import { Save } from 'lucide-react';
import { useUser } from '../context/UserContext';
import { api } from '../api/client';

export default function Settings() {
  const { user, refreshUser } = useUser();
  const [form, setForm] = useState({
    name: user?.name || '',
    email: user?.email || '',
    activity_level: user?.activity_level || 'Moderate',
    food_preference: user?.food_preference || 'Vegetarian',
    sleep_hours: user?.sleep_hours || '7-8',
    budget: user?.budget || 'Medium',
  });
  const [saved, setSaved] = useState(false);
  const [saving, setSaving] = useState(false);

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));

  const save = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.updateProfile(form);
      await refreshUser();
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    } finally { setSaving(false); }
  };

  const inputCls = 'w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-green-400';

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Settings</h1>
        <p className="text-slate-500 text-sm mt-1">Update your account preferences</p>
      </div>

      <form onSubmit={save} className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="text-sm text-slate-600">Full Name</label>
            <input className={`${inputCls} mt-1`} value={form.name} onChange={(e) => set('name', e.target.value)} />
          </div>
          <div>
            <label className="text-sm text-slate-600">Email</label>
            <input className={`${inputCls} mt-1`} type="email" value={form.email} onChange={(e) => set('email', e.target.value)} />
          </div>
          <div>
            <label className="text-sm text-slate-600">Activity Level</label>
            <select className={`${inputCls} mt-1`} value={form.activity_level} onChange={(e) => set('activity_level', e.target.value)}>
              <option>Sedentary</option><option>Light</option><option>Moderate</option><option>Active</option>
            </select>
          </div>
          <div>
            <label className="text-sm text-slate-600">Food Preference</label>
            <select className={`${inputCls} mt-1`} value={form.food_preference} onChange={(e) => set('food_preference', e.target.value)}>
              <option>Vegetarian</option><option>Non-Vegetarian</option><option>Vegan</option><option>Eggitarian</option>
            </select>
          </div>
          <div>
            <label className="text-sm text-slate-600">Sleep Hours</label>
            <select className={`${inputCls} mt-1`} value={form.sleep_hours} onChange={(e) => set('sleep_hours', e.target.value)}>
              <option>Less than 6</option><option>6-7</option><option>7-8</option><option>More than 8</option>
            </select>
          </div>
          <div>
            <label className="text-sm text-slate-600">Budget</label>
            <select className={`${inputCls} mt-1`} value={form.budget} onChange={(e) => set('budget', e.target.value)}>
              <option>Low</option><option>Medium</option><option>High</option>
            </select>
          </div>
        </div>

        <div className="flex items-center gap-3 pt-2">
          <button type="submit" disabled={saving} className="flex items-center gap-2 px-5 py-2.5 bg-green-500 text-white text-sm rounded-lg hover:bg-green-600 disabled:opacity-50">
            <Save className="w-4 h-4" /> {saving ? 'Saving...' : 'Save Changes'}
          </button>
          {saved && <span className="text-sm text-green-600">Settings saved!</span>}
        </div>
      </form>

      <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-sm text-amber-800">
        <strong>Medical Disclaimer:</strong> HealthMate provides educational recommendations only.
        Always consult a qualified healthcare professional for medical advice.
      </div>
    </div>
  );
}
