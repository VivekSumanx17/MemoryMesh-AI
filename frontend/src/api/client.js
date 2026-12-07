import axios from "axios";

let accessPassword = "";

export function setAccessPassword(password) {
  accessPassword = password;
}

export function clearAccessPassword() {
  accessPassword = "";
}

const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_BASE_URL ||
    "http://127.0.0.1:8000/api",

  timeout: 60000,

  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  if (accessPassword) {
    config.headers.Authorization =
      `Bearer ${accessPassword}`;
  }

  return config;
});

export default api;