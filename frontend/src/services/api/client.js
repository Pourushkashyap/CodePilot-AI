import axios from "axios";
import { tokenStorage } from "../../lib/tokenStorage.js";

export const API_URL = import.meta.env.VITE_API_URL || "/api";

const client = axios.create({ baseURL: API_URL });

client.interceptors.request.use((config) => {
  const token = tokenStorage.getToken();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) {
      tokenStorage.clear();
      // AuthProvider listens and clears user state; route guards then
      // redirect to /login without a full-page reload.
      window.dispatchEvent(new CustomEvent("cp:unauthorized"));
    }
    return Promise.reject(error);
  }
);

export default client;
