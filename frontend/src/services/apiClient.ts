import axios from 'axios';

// Create a reusable Axios instance with the backend base URL.
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 120000,
});

// Add a request interceptor to attach common headers before each request.
apiClient.interceptors.request.use(
  (config) => {
    config.headers = config.headers ?? {};
    // Don't override Content-Type for FormData (file uploads).
    // Axios auto-sets 'multipart/form-data' with the correct boundary.
    if (!(config.data instanceof FormData)) {
      config.headers['Content-Type'] = 'application/json';
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Add a response interceptor to handle common API errors gracefully.
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      console.error('API error:', error.response.status, error.response.data);
    } else if (error.request) {
      console.error('No response received from server:', error.request);
    } else {
      console.error('Request setup error:', error.message);
    }

    return Promise.reject(error);
  }
);

export { apiClient };
