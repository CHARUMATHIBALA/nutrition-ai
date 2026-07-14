export default function MealCard({ meal, onToggle }) {
  return (
    <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm flex flex-col">
      <div className="h-36 overflow-hidden">
        <img src={meal.image} alt={meal.name} className="w-full h-full object-cover" />
      </div>
      <div className="p-4 flex-1 flex flex-col">
        <p className="text-xs font-medium text-green-600 uppercase tracking-wide">{meal.label}</p>
        <h3 className="font-semibold text-slate-800 mt-1 text-sm leading-tight">{meal.name}</h3>
        <p className="text-sm text-slate-500 mt-1">{meal.calories} kcal</p>
        <div className="flex flex-wrap gap-1 mt-2">
          {(meal.tags || []).map((tag) => (
            <span key={tag} className="text-xs bg-green-50 text-green-700 px-2 py-0.5 rounded-full">{tag}</span>
          ))}
        </div>
        {onToggle && (
          <button
            onClick={() => onToggle(meal)}
            className={`mt-3 text-xs py-1.5 rounded-lg border transition-colors ${
              meal.completed
                ? 'bg-green-500 text-white border-green-500'
                : 'border-slate-200 text-slate-600 hover:border-green-400'
            }`}
          >
            {meal.completed ? '✓ Completed' : 'Mark Done'}
          </button>
        )}
      </div>
    </div>
  );
}
