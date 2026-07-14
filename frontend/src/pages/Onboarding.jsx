import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Heart, ClipboardList, LogOut } from 'lucide-react';
import { useUser } from '../context/UserContext';

const STEPS = [
  { id: 1, title: 'Personal Information' },
  { id: 2, title: 'Body Information' },
  { id: 3, title: 'Medical Information' },
  { id: 4, title: 'Lifestyle' },
  { id: 5, title: 'Diet Preferences' },
  { id: 6, title: 'Food Allergies' },
  { id: 7, title: 'Health Goals' },
  { id: 8, title: 'Location' },
];

const initialForm = {
  // Personal Information
  name: '', email: '', phone_number: '', age: '', gender: 'Female',
  // Body Information
  height: '', weight: '',
  // Medical Information
  disease: 'none', disease_severity: 'none', disease_duration: '',
  // Lifestyle
  activity_level: 'Moderate', sleep_hours: '7-8', smoking_status: 'Non-smoker', alcohol_consumption: 'None',
  // Diet Preferences
  food_preference: 'Vegetarian',
  // Food Allergies
  allergy_milk: false, allergy_nuts: false, allergy_seafood: false, allergy_egg: false, allergy_gluten: false,
  // Health Goals
  goal_weight_loss: false, goal_weight_gain: false, goal_maintain_weight: false,
  goal_muscle_gain: false, goal_reduce_sugar: false, goal_reduce_cholesterol: false,
  goal_improve_kidney_health: false,
  // Location
  state: '', city: '',
  // Legacy fields for compatibility
  medical_conditions: '', cuisine_preference: 'South Indian', budget: 'Medium',
  goal_type: 'weight_loss', target_weight_loss: 5,
};

function Field({ label, children }) {
  return (
    <div>
      <label className="block text-sm font-medium text-slate-700 mb-1.5">{label}</label>
      {children}
    </div>
  );
}

const inputCls = 'w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-green-400 focus:border-transparent';

export default function Onboarding() {
  const [step, setStep] = useState(1);
  const [form, setForm] = useState(initialForm);
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);
  const { register, logout } = useUser();
  const navigate = useNavigate();

  const set = (key, val) => setForm((f) => ({ ...f, [key]: val }));

  const toggleAllergy = (allergy) => {
    setForm((f) => ({ ...f, [allergy]: !f[allergy] }));
  };

  const toggleGoal = (goal) => {
    setForm((f) => ({ ...f, [goal]: !f[goal] }));
  };

  const calculateBMI = () => {
    const h = parseFloat(form.height);
    const w = parseFloat(form.weight);
    if (h && w) {
      const bmi = w / ((h / 100) ** 2);
      return bmi.toFixed(1);
    }
    return '';
  };

  const handleDiseaseChange = (value) => {
    set('disease', value);
    // Auto-set severity to None when No Disease is selected
    if (value === 'none') {
      set('disease_severity', 'none');
    }
  };

  const shouldShowSeverity = () => {
    const diseasesWithSeverity = ['diabetes', 'obesity', 'kidney'];
    return diseasesWithSeverity.includes(form.disease);
  };

  const handleSubmit = async () => {
    setSaving(true);
    setError('');
    try {
      // Validate required fields
      if (!form.name || !form.email || !form.age || !form.height || !form.weight) {
        setError('Please fill in all required fields (Name, Email, Age, Height, Weight)');
        return;
      }
      
      // Validate disease and severity
      if (form.disease === 'none') {
        // When no disease, severity must be none
        if (form.disease_severity !== 'none') {
          set('disease_severity', 'none');
        }
      } else if (['diabetes', 'obesity', 'kidney'].includes(form.disease)) {
        // For diseases that require severity, validate severity is provided
        if (!['mild', 'moderate', 'severe'].includes(form.disease_severity)) {
          setError('Please select a valid severity level (Mild, Moderate, or Severe) for your disease.');
          return;
        }
      } else {
        // For other diseases (hypertension, heart_disease), severity should be none
        if (form.disease_severity !== 'none') {
          set('disease_severity', 'none');
        }
      }
      
      await register({
        ...form,
        age: parseInt(form.age) || 25,
        height: parseFloat(form.height) || 170,
        weight: parseFloat(form.weight) || 65,
        medical_conditions: form.medical_conditions,
        region: form.cuisine_preference,
      });
      navigate('/dashboard');
    } catch (e) {
      setError(e.message);
    } finally {
      setSaving(false);
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-green-500 rounded-lg flex items-center justify-center">
            <Heart className="w-5 h-5 text-white" fill="white" />
          </div>
          <span className="font-bold text-lg">HealthMate</span>
        </div>
        <button onClick={handleLogout} className="flex items-center gap-2 text-sm text-slate-500 hover:text-red-500">
          <LogOut className="w-4 h-4" /> Logout
        </button>
      </header>

      <div className="max-w-5xl mx-auto p-6 flex gap-8">
        <div className="w-64 shrink-0">
          <div className="bg-green-50 rounded-2xl p-6 mb-6 text-center">
            <ClipboardList className="w-16 h-16 text-green-500 mx-auto mb-3" />
            <p className="text-sm text-green-700 font-medium">Your health journey starts here</p>
          </div>
          <div className="space-y-3">
            {STEPS.map((s) => (
              <div key={s.id} className={`flex items-center gap-3 p-3 rounded-lg ${
                step === s.id ? 'bg-green-50 border border-green-200' : 'text-slate-400'
              }`}>
                <div className={`w-7 h-7 rounded-full flex items-center justify-center text-sm font-bold ${
                  step >= s.id ? 'bg-green-500 text-white' : 'bg-slate-200 text-slate-500'
                }`}>{s.id}</div>
                <span className={`text-sm font-medium ${step === s.id ? 'text-green-700' : ''}`}>{s.title}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="flex-1 bg-white rounded-2xl border border-slate-200 p-8 shadow-sm">
          <h1 className="text-2xl font-bold text-slate-800">Complete Your Profile</h1>
          <p className="text-slate-500 text-sm mt-1 mb-6">Please fill in your details to get personalized recommendations.</p>

          {step === 1 && (
            <div className="grid grid-cols-2 gap-4">
              <Field label="Full Name"><input className={inputCls} value={form.name} onChange={(e) => set('name', e.target.value)} placeholder="Ananya Sharma" /></Field>
              <Field label="Email"><input className={inputCls} type="email" value={form.email} onChange={(e) => set('email', e.target.value)} placeholder="ananya@example.com" /></Field>
              <Field label="Phone Number"><input className={inputCls} type="tel" value={form.phone_number} onChange={(e) => set('phone_number', e.target.value)} placeholder="+91 9876543210" /></Field>
              <Field label="Age"><input className={inputCls} type="number" value={form.age} onChange={(e) => set('age', e.target.value)} placeholder="28" /></Field>
              <Field label="Gender">
                <select className={inputCls} value={form.gender} onChange={(e) => set('gender', e.target.value)}>
                  <option>Female</option><option>Male</option><option>Other</option>
                </select>
              </Field>
            </div>
          )}

          {step === 2 && (
            <div className="grid grid-cols-2 gap-4">
              <Field label="Height (cm)"><input className={inputCls} type="number" value={form.height} onChange={(e) => set('height', e.target.value)} placeholder="165" /></Field>
              <Field label="Weight (kg)"><input className={inputCls} type="number" value={form.weight} onChange={(e) => set('weight', e.target.value)} placeholder="62" /></Field>
              <Field label="BMI (Auto-calculated)">
                <input className={inputCls} type="text" value={calculateBMI()} readOnly placeholder="24.2" />
              </Field>
            </div>
          )}

          {step === 3 && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <Field label="Current Disease">
                  <select className={inputCls} value={form.disease} onChange={(e) => handleDiseaseChange(e.target.value)}>
                    <option value="none">No Disease</option>
                    <option value="diabetes">Diabetes</option>
                    <option value="hypertension">Hypertension</option>
                    <option value="obesity">Obesity</option>
                    <option value="kidney">Kidney Disease</option>
                    <option value="heart_disease">Heart Disease</option>
                  </select>
                </Field>
                {shouldShowSeverity() && (
                  <Field label="Disease Severity">
                    <select className={inputCls} value={form.disease_severity} onChange={(e) => set('disease_severity', e.target.value)}>
                      <option value="mild">Mild</option><option value="moderate">Moderate</option><option value="severe">Severe</option>
                    </select>
                  </Field>
                )}
              </div>
              {form.disease !== 'none' && (
                <Field label="Disease Duration">
                  <input className={inputCls} value={form.disease_duration} onChange={(e) => set('disease_duration', e.target.value)} placeholder="e.g., 2 years, 6 months" />
                </Field>
              )}
            </div>
          )}

          {step === 4 && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <Field label="Physical Activity Level">
                  <select className={inputCls} value={form.activity_level} onChange={(e) => set('activity_level', e.target.value)}>
                    <option>Sedentary</option><option>Light</option><option>Moderate</option><option>Active</option>
                  </select>
                </Field>
                <Field label="Sleep Hours">
                  <select className={inputCls} value={form.sleep_hours} onChange={(e) => set('sleep_hours', e.target.value)}>
                    <option>Less than 6</option><option>6-7</option><option>7-8</option><option>More than 8</option>
                  </select>
                </Field>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <Field label="Smoking Status">
                  <select className={inputCls} value={form.smoking_status} onChange={(e) => set('smoking_status', e.target.value)}>
                    <option>Non-smoker</option><option>Former smoker</option><option>Current smoker</option>
                  </select>
                </Field>
                <Field label="Alcohol Consumption">
                  <select className={inputCls} value={form.alcohol_consumption} onChange={(e) => set('alcohol_consumption', e.target.value)}>
                    <option>None</option><option>Occasional</option><option>Moderate</option><option>Heavy</option>
                  </select>
                </Field>
              </div>
            </div>
          )}

          {step === 5 && (
            <div className="space-y-4">
              <Field label="Food Preference">
                <div className="grid grid-cols-2 gap-2">
                  {['Vegetarian', 'Non-Vegetarian', 'Eggitarian', 'Vegan'].map((v) => (
                    <label key={v} className={`p-3 rounded-lg border cursor-pointer text-sm text-center ${
                      form.food_preference === v ? 'border-green-400 bg-green-50 text-green-700' : 'border-slate-200'
                    }`}>
                      <input type="radio" name="food" className="sr-only" checked={form.food_preference === v} onChange={() => set('food_preference', v)} />
                      {v}
                    </label>
                  ))}
                </div>
              </Field>
            </div>
          )}

          {step === 6 && (
            <div className="space-y-4">
              <Field label="Food Allergies">
                <div className="grid grid-cols-3 gap-2">
                  {[
                    { key: 'allergy_milk', label: 'Milk' },
                    { key: 'allergy_nuts', label: 'Nuts' },
                    { key: 'allergy_seafood', label: 'Seafood' },
                    { key: 'allergy_egg', label: 'Egg' },
                    { key: 'allergy_gluten', label: 'Gluten' },
                  ].map(({ key, label }) => (
                    <label key={key} className={`flex items-center gap-2 p-2.5 rounded-lg border cursor-pointer text-sm ${
                      form[key] ? 'border-red-400 bg-red-50' : 'border-slate-200'
                    }`}>
                      <input type="checkbox" checked={form[key]} onChange={() => toggleAllergy(key)} className="accent-red-500" />
                      {label}
                    </label>
                  ))}
                </div>
              </Field>
            </div>
          )}

          {step === 7 && (
            <div className="space-y-4">
              <Field label="Health Goals (Select all that apply)">
                <div className="grid grid-cols-2 gap-2">
                  {[
                    { key: 'goal_weight_loss', label: 'Weight Loss' },
                    { key: 'goal_weight_gain', label: 'Weight Gain' },
                    { key: 'goal_maintain_weight', label: 'Maintain Weight' },
                    { key: 'goal_muscle_gain', label: 'Muscle Gain' },
                    { key: 'goal_reduce_sugar', label: 'Reduce Sugar' },
                    { key: 'goal_reduce_cholesterol', label: 'Reduce Cholesterol' },
                    { key: 'goal_improve_kidney_health', label: 'Improve Kidney Health' },
                  ].map(({ key, label }) => (
                    <label key={key} className={`flex items-center gap-2 p-2.5 rounded-lg border cursor-pointer text-sm ${
                      form[key] ? 'border-green-400 bg-green-50' : 'border-slate-200'
                    }`}>
                      <input type="checkbox" checked={form[key]} onChange={() => toggleGoal(key)} className="accent-green-500" />
                      {label}
                    </label>
                  ))}
                </div>
              </Field>
            </div>
          )}

          {step === 8 && (
            <div className="grid grid-cols-2 gap-4">
              <Field label="State"><input className={inputCls} value={form.state} onChange={(e) => set('state', e.target.value)} placeholder="e.g., Karnataka" /></Field>
              <Field label="City"><input className={inputCls} value={form.city} onChange={(e) => set('city', e.target.value)} placeholder="e.g., Bangalore" /></Field>
            </div>
          )}

          {error && <p className="text-red-500 text-sm mt-4">{error}</p>}

          <div className="flex justify-between mt-8">
            {step > 1 ? (
              <button onClick={() => setStep(step - 1)} className="px-5 py-2.5 text-sm border border-slate-200 rounded-lg hover:bg-slate-50">Back</button>
            ) : <div />}
            {step < 8 ? (
              <button onClick={() => setStep(step + 1)} className="px-6 py-2.5 text-sm bg-green-500 text-white rounded-lg hover:bg-green-600 font-medium">Continue</button>
            ) : (
              <button onClick={handleSubmit} disabled={saving} className="px-6 py-2.5 text-sm bg-green-500 text-white rounded-lg hover:bg-green-600 font-medium disabled:opacity-50">
                {saving ? 'Saving...' : 'Save & Continue'}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
