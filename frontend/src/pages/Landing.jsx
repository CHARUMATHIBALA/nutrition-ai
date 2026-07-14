import { useNavigate } from 'react-router-dom';
import { Heart, ArrowRight, CheckCircle, UtensilsCrossed, Dumbbell, Scale } from 'lucide-react';

export default function Landing() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm border-b border-slate-200 px-6 py-4">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-10 h-10 bg-green-500 rounded-lg flex items-center justify-center">
              <Heart className="w-6 h-6 text-white" fill="white" />
            </div>
            <span className="font-bold text-xl text-slate-800">HealthMate</span>
          </div>
          <div className="flex items-center gap-4">
            <button
              onClick={() => navigate('/login')}
              className="px-4 py-2 text-sm font-medium text-slate-600 hover:text-green-600 transition-colors"
            >
              Login
            </button>
            <button
              onClick={() => navigate('/onboarding')}
              className="px-5 py-2 text-sm font-medium bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors"
            >
              Sign Up
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="max-w-6xl mx-auto px-6 py-20">
        <div className="grid md:grid-cols-2 gap-12 items-center">
          <div>
            <h1 className="text-5xl font-bold text-slate-800 mb-6 leading-tight">
              Your Personalized
              <span className="text-green-600 block">Health Journey</span>
            </h1>
            <p className="text-lg text-slate-600 mb-8 leading-relaxed">
              Get AI-powered nutrition recommendations, personalized meal plans, and exercise routines 
              tailored to your health conditions and goals.
            </p>
            <div className="flex gap-4">
              <button
                onClick={() => navigate('/onboarding')}
                className="px-6 py-3 bg-green-500 text-white rounded-lg font-medium hover:bg-green-600 transition-colors flex items-center gap-2"
              >
                Get Started Free
                <ArrowRight className="w-5 h-5" />
              </button>
              <button
                onClick={() => navigate('/login')}
                className="px-6 py-3 border border-slate-300 text-slate-700 rounded-lg font-medium hover:bg-slate-50 transition-colors"
              >
                Login
              </button>
            </div>
          </div>
          <div className="hidden md:block">
            <div className="bg-white rounded-2xl shadow-xl p-8 border border-slate-100">
              <div className="space-y-4">
                <div className="flex items-center gap-3 p-4 bg-green-50 rounded-lg">
                  <CheckCircle className="w-6 h-6 text-green-600" />
                  <span className="text-sm font-medium text-slate-700">Personalized meal plans</span>
                </div>
                <div className="flex items-center gap-3 p-4 bg-blue-50 rounded-lg">
                  <UtensilsCrossed className="w-6 h-6 text-blue-600" />
                  <span className="text-sm font-medium text-slate-700">Disease-specific nutrition</span>
                </div>
                <div className="flex items-center gap-3 p-4 bg-purple-50 rounded-lg">
                  <Dumbbell className="w-6 h-6 text-purple-600" />
                  <span className="text-sm font-medium text-slate-700">Custom exercise routines</span>
                </div>
                <div className="flex items-center gap-3 p-4 bg-orange-50 rounded-lg">
                  <Scale className="w-6 h-6 text-orange-600" />
                  <span className="text-sm font-medium text-slate-700">Weight tracking & goals</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="bg-white py-16">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="text-3xl font-bold text-slate-800 text-center mb-12">
            Everything You Need for Better Health
          </h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-green-100 rounded-xl flex items-center justify-center mx-auto mb-4">
                <UtensilsCrossed className="w-8 h-8 text-green-600" />
              </div>
              <h3 className="text-lg font-semibold text-slate-800 mb-2">Smart Meal Plans</h3>
              <p className="text-slate-600 text-sm">
                AI-generated meal plans based on your health conditions, preferences, and goals.
              </p>
            </div>
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-blue-100 rounded-xl flex items-center justify-center mx-auto mb-4">
                <Dumbbell className="w-8 h-8 text-blue-600" />
              </div>
              <h3 className="text-lg font-semibold text-slate-800 mb-2">Exercise Plans</h3>
              <p className="text-slate-600 text-sm">
                Customized exercise routines that adapt to your fitness level and health needs.
              </p>
            </div>
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-purple-100 rounded-xl flex items-center justify-center mx-auto mb-4">
                <Scale className="w-8 h-8 text-purple-600" />
              </div>
              <h3 className="text-lg font-semibold text-slate-800 mb-2">Progress Tracking</h3>
              <p className="text-slate-600 text-sm">
                Track your weight, goals, and health metrics with intuitive dashboards and reports.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-16 bg-gradient-to-r from-green-500 to-green-600">
        <div className="max-w-4xl mx-auto px-6 text-center">
          <h2 className="text-3xl font-bold text-white mb-4">Start Your Health Journey Today</h2>
          <p className="text-green-100 mb-8">
            Join thousands of users who have transformed their health with personalized nutrition and fitness plans.
          </p>
          <button
            onClick={() => navigate('/onboarding')}
            className="px-8 py-4 bg-white text-green-600 rounded-lg font-semibold hover:bg-green-50 transition-colors"
          >
            Create Free Account
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-slate-800 text-slate-400 py-8">
        <div className="max-w-6xl mx-auto px-6 text-center text-sm">
          <p>© 2026 HealthMate. Your personalized health companion.</p>
        </div>
      </footer>
    </div>
  );
}
