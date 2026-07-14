import { useUser } from '../context/UserContext';
import { User, Mail, Activity, UtensilsCrossed, Target, MapPin, Phone } from 'lucide-react';

function InfoRow({ label, value }) {
  return (
    <div className="flex justify-between py-3 border-b border-slate-50 last:border-0">
      <span className="text-sm text-slate-500">{label}</span>
      <span className="text-sm font-medium text-slate-800">{value || '—'}</span>
    </div>
  );
}

function InfoRowWithBadge({ label, value, badge }) {
  return (
    <div className="flex justify-between py-3 border-b border-slate-50 last:border-0">
      <span className="text-sm text-slate-500">{label}</span>
      <div className="flex items-center gap-2">
        {badge && <span className="px-2 py-0.5 bg-green-100 text-green-700 text-xs rounded-full">Yes</span>}
        <span className="text-sm font-medium text-slate-800">{value || '—'}</span>
      </div>
    </div>
  );
}

export default function Profile() {
  const { user } = useUser();
  if (!user) return null;

  const allergies = [
    user.allergy_milk && 'Milk',
    user.allergy_nuts && 'Nuts',
    user.allergy_seafood && 'Seafood',
    user.allergy_egg && 'Egg',
    user.allergy_gluten && 'Gluten',
  ].filter(Boolean);

  const goals = [
    user.goal_weight_loss && 'Weight Loss',
    user.goal_weight_gain && 'Weight Gain',
    user.goal_maintain_weight && 'Maintain Weight',
    user.goal_muscle_gain && 'Muscle Gain',
    user.goal_reduce_sugar && 'Reduce Sugar',
    user.goal_reduce_cholesterol && 'Reduce Cholesterol',
    user.goal_improve_kidney_health && 'Improve Kidney Health',
  ].filter(Boolean);

  const sections = [
    {
      title: 'Personal Information', icon: User,
      rows: [
        ['Full Name', user.name],
        ['Email', user.email],
        ['Phone', user.phone_number],
        ['Age', user.age],
        ['Gender', user.gender],
      ],
    },
    {
      title: 'Body Information', icon: Activity,
      rows: [
        ['Height', `${user.height} cm`],
        ['Weight', `${user.weight} kg`],
        ['BMI', `${user.bmi} (${user.bmi_category})`],
      ],
    },
    {
      title: 'Medical Information', icon: Activity,
      rows: [
        ['Disease', user.disease?.replace('_', ' ') || 'None'],
        ['Severity', user.disease_severity],
        ['Disease Duration', user.disease_duration],
      ],
    },
    {
      title: 'Lifestyle', icon: Activity,
      rows: [
        ['Activity Level', user.activity_level],
        ['Sleep Hours', user.sleep_hours],
        ['Smoking Status', user.smoking_status],
        ['Alcohol Consumption', user.alcohol_consumption],
      ],
    },
    {
      title: 'Diet Preferences', icon: UtensilsCrossed,
      rows: [
        ['Food Preference', user.food_preference],
      ],
    },
    {
      title: 'Food Allergies', icon: UtensilsCrossed,
      rows: allergies.length > 0 ? allergies.map(a => [a, 'Yes', true]) : [['None', 'No', false]],
    },
    {
      title: 'Health Goals', icon: Target,
      rows: goals.length > 0 ? goals.map(g => [g, 'Active', true]) : [['None specified', 'No', false]],
    },
    {
      title: 'Location', icon: MapPin,
      rows: [
        ['State', user.state],
        ['City', user.city],
      ],
    },
  ];

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Profile</h1>
        <p className="text-slate-500 text-sm mt-1">Your health profile and preferences</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm flex items-center gap-4">
        <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center text-2xl font-bold text-green-700">
          {user.name?.[0]?.toUpperCase() || 'U'}
        </div>
        <div>
          <h2 className="font-bold text-lg text-slate-800">{user.name}</h2>
          {user.email && (
            <p className="text-sm text-slate-500 flex items-center gap-1"><Mail className="w-3.5 h-3.5" />{user.email}</p>
          )}
          {user.phone_number && (
            <p className="text-sm text-slate-500 flex items-center gap-1"><Phone className="w-3.5 h-3.5" />{user.phone_number}</p>
          )}
        </div>
      </div>

      {sections.map(({ title, icon: Icon, rows }) => (
        <div key={title} className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <Icon className="w-5 h-5 text-green-500" />
            <h3 className="font-semibold text-slate-800">{title}</h3>
          </div>
          {rows.map(([label, value, badge]) => 
            badge ? <InfoRowWithBadge key={label} label={label} value={value} badge={badge} /> : <InfoRow key={label} label={label} value={value} />
          )}
        </div>
      ))}
    </div>
  );
}
