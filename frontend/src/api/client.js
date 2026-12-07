
import axios from "axios";

let accessPassword = "";
let demoMode = false;

const OWNER_API_URL =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000/api";

const DEMO_API_URL =
  import.meta.env.VITE_DEMO_API_BASE_URL;

export const isDemoAvailable = Boolean(DEMO_API_URL);

export function setAccessPassword(password) {
  demoMode = false;
  accessPassword = password;
}

export function setDemoMode() {
  if (!DEMO_API_URL) {
    throw new Error("Demo backend is not configured.");
  }

  accessPassword = "";
  demoMode = true;
}

export function clearAccessPassword() {
  accessPassword = "";
  demoMode = false;
}

export function isDemoMode() {
  return demoMode;
}

const api = axios.create({
  baseURL: OWNER_API_URL,
  timeout: 60000,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {

  config.baseURL = demoMode
    ? DEMO_API_URL
    : OWNER_API_URL;

  if (!demoMode && accessPassword) {
    config.headers.Authorization =
      `Bearer ${accessPassword}`;
  } else {
    delete config.headers.Authorization;
  }

  return config;
});

export default api;
