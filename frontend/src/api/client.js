import axios from "axios";

const client = axios.create({
  baseURL: "/api",
});

client.interceptors.request.use((config) => {
  const token = localStorage.getItem("cp_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authApi = {
  register: (email, password) =>
    client.post("/register", { email, password }).then((r) => r.data),
  login: (email, password) =>
    client.post("/login", { email, password }).then((r) => r.data),
};

export const projectApi = {
  list: () => client.get("/projects").then((r) => r.data),
  ingest: (source) => client.post("/ingest", { source }).then((r) => r.data),
  messages: (projectId) =>
    client.get(`/projects/${projectId}/messages`).then((r) => r.data),
};

export const askApi = {
  ask: (projectId, question) =>
    client.post("/ask", { project_id: projectId, question }).then((r) => r.data),
};

export const dependencyApi = {
  affected: (projectId, file) =>
    client
      .get(`/dependencies/${projectId}/affected`, { params: { file } })
      .then((r) => r.data),
  imports: (projectId, file) =>
    client
      .get(`/dependencies/${projectId}/imports`, { params: { file } })
      .then((r) => r.data),
  circular: (projectId) =>
    client.get(`/dependencies/${projectId}/circular`).then((r) => r.data),
};

export default client;
