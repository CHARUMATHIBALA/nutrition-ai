import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || '';

const apiClient = axios.create({
    baseURL: API_BASE,
    withCredentials: true,
    headers: {
        'Content-Type': 'application/json',
    },
});

apiClient.interceptors.response.use(
    (response) => response.data,
    (error) => {
        const message = error.response?.data?.error || error.message || 'Request failed';
        throw new Error(message);
    }
);

export const api = {
    register: (body) => apiClient.post('/api/register', body),
    login: (body) => apiClient.post('/api/login', body),
    logout: () => apiClient.post('/api/logout'),
    getUser: () => apiClient.get('/api/user'),
    getDashboard: () => apiClient.get('/api/dashboard'),
    getMealPlan: (params = {}) => apiClient.get('/api/meal-plan', { params }),
    getWeeklyExercise: () => apiClient.get('/api/weekly-exercise'),
    completeExercise: (day) => apiClient.post('/api/exercise/complete', { day }),
    completeMeal: (day, meal_type) => apiClient.post('/api/meal/complete', { day, meal_type }),
    getWeightHistory: () => apiClient.get('/api/weight-history'),
    addWeight: (weight) => {
        const form = new FormData();
        form.append('weight', weight);
        return fetch(`${API_BASE}/add_weight`, { method: 'POST', credentials: 'include', body: form });
    },
    getGoals: () => apiClient.get('/api/goals'),
    createGoal: (body) => apiClient.post('/api/goals', body),
    updateProfile: (body) => apiClient.put('/api/user/profile', body),
    // Nutrition recommendation endpoints
    recommendFoods: (data) => apiClient.post('/api/recommend', data),
    getDiseases: () => apiClient.get('/api/diseases'),
    getNutrientWeights: (disease, severity) => apiClient.get('/api/weights', { params: { disease, severity } }),
    getMarkerInfo: (disease) => apiClient.get('/api/marker-info', { params: { disease } }),
    submitFeedback: (data) => apiClient.post('/api/feedback', data),
    // Exercise endpoints
    getExercises: (disease, severity) => apiClient.get('/api/exercises', { params: { disease, severity } }),
    getExerciseRecommendations: (data) => apiClient.post('/api/exercise-recommend', data),
    getTodayExercise: () => apiClient.get('/api/today-exercise'),
};
