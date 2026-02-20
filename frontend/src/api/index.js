import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor: attach JWT token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor: handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      const refreshToken = localStorage.getItem('refresh_token');
      if (refreshToken) {
        try {
          const response = await axios.post(`${API_BASE}/auth/token/refresh/`, {
            refresh: refreshToken,
          });
          const { access } = response.data;
          localStorage.setItem('access_token', access);
          originalRequest.headers.Authorization = `Bearer ${access}`;
          return api(originalRequest);
        } catch (refreshError) {
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          window.location.href = '/login';
          return Promise.reject(refreshError);
        }
      }
    }
    return Promise.reject(error);
  }
);

export default api;

// ===================== AUTH =====================
export const authAPI = {
  login: (username, password) =>
    api.post('/auth/login/', { username, password }),
  register: (data) => api.post('/auth/register/', data),
  getProfile: () => api.get('/auth/profile/'),
  updateProfile: (data) => api.patch('/auth/profile/', data),
  changePassword: (data) => api.post('/auth/change-password/', data),
};

// ===================== PATIENTS =====================
export const patientsAPI = {
  list: (params) => api.get('/patients/', { params }),
  get: (id) => api.get(`/patients/${id}/`),
  create: (data) => api.post('/patients/', data),
  update: (id, data) => api.patch(`/patients/${id}/`, data),
  search: (q) => api.get('/patients/search/', { params: { q } }),
  myProfile: () => api.get('/patients/me/'),
};

// ===================== SCHEDULING =====================
export const schedulingAPI = {
  getDentists: () => api.get('/scheduling/dentists/'),
  getDentist: (id) => api.get(`/scheduling/dentists/${id}/`),
  getAvailability: (params) => api.get('/scheduling/availability/', { params }),
  getAvailableDates: (params) =>
    api.get('/scheduling/available-dates/', { params }),
  getDentistSchedule: (dentistId) =>
    api.get(`/scheduling/dentists/${dentistId}/schedule/`),
  createSchedule: (dentistId, data) =>
    api.post(`/scheduling/dentists/${dentistId}/schedule/`, data),
  updateSchedule: (id, data) =>
    api.patch(`/scheduling/schedules/${id}/`, data),
  deleteSchedule: (id) => api.delete(`/scheduling/schedules/${id}/`),
  getOverrides: (dentistId) =>
    api.get(`/scheduling/dentists/${dentistId}/overrides/`),
  createOverride: (dentistId, data) =>
    api.post(`/scheduling/dentists/${dentistId}/overrides/`, data),
  deleteOverride: (id) => api.delete(`/scheduling/overrides/${id}/`),
};

// ===================== APPOINTMENTS =====================
export const appointmentsAPI = {
  list: (params) => api.get('/appointments/', { params }),
  get: (id) => api.get(`/appointments/${id}/`),
  today: () => api.get('/appointments/today/'),
  guestBook: (data) => api.post('/appointments/book/guest/', data),
  receptionistBook: (data) =>
    api.post('/appointments/book/receptionist/', data),
  cancel: (id, reason) =>
    api.post(`/appointments/${id}/cancel/`, { reason }),
  checkIn: (id) => api.post(`/appointments/${id}/check-in/`),
  complete: (id, notes) =>
    api.post(`/appointments/${id}/complete/`, { notes }),
  noShow: (id) => api.post(`/appointments/${id}/no-show/`),
  // Waitlist
  getWaitlist: () => api.get('/appointments/waitlist/'),
  addToWaitlist: (data) => api.post('/appointments/waitlist/', data),
  cancelWaitlist: (id) =>
    api.post(`/appointments/waitlist/${id}/cancel/`),
};

// ===================== CLINIC CONFIG =====================
export const clinicAPI = {
  getInfo: () => api.get('/clinic/info/'),
  getSettings: () => api.get('/clinic/settings/'),
  updateSettings: (data) => api.patch('/clinic/settings/', data),
  getAppointmentTypes: () => api.get('/clinic/appointment-types/'),
  createAppointmentType: (data) => api.post('/clinic/appointment-types/', data),
  updateAppointmentType: (id, data) =>
    api.patch(`/clinic/appointment-types/${id}/`, data),
  deleteAppointmentType: (id) =>
    api.delete(`/clinic/appointment-types/${id}/`),
  getHolidays: () => api.get('/clinic/holidays/'),
  createHoliday: (data) => api.post('/clinic/holidays/', data),
  deleteHoliday: (id) => api.delete(`/clinic/holidays/${id}/`),
};

// ===================== NOTIFICATIONS =====================
export const notificationsAPI = {
  list: (params) => api.get('/notifications/', { params }),
  failed: () => api.get('/notifications/failed/'),
};
