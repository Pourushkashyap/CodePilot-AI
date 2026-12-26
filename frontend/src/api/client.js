import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "/api";

const client = axios.create({
  baseURL: API_URL,
});


client.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("cp_token");

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);


client.interceptors.response.use(
  (response) => response,

  (error) => {
    if (error?.response?.status === 401) {
      localStorage.removeItem("cp_token");
      localStorage.removeItem("cp_email");
      localStorage.removeItem("cp_user_id");
      localStorage.removeItem("cp_user");

      if (window.location.pathname !== "/login") {
        window.location.href = "/login";
      }
    }

    return Promise.reject(error);
  }
);


export const authApi = {
  register: (email, password) =>
    client
      .post("/register", {
        email,
        password,
      })
      .then((r) => r.data),

  login: (email, password) =>
    client
      .post("/login", {
        email,
        password,
      })
      .then((r) => r.data),
};


export const projectApi = {
  list: () =>
    client
      .get("/projects")
      .then((r) => r.data),

  ingest: (source) =>
    client
      .post("/ingest", {
        source,
      })
      .then((r) => r.data),

  messages: (projectId) =>
    client
      .get(`/projects/${projectId}/messages`)
      .then((r) => r.data),
};


export const askApi = {
  ask: (projectId, question) =>
    client
      .post("/ask", {
        project_id: projectId,
        question,
      })
      .then((r) => r.data),

  stream: async (projectId, question, onChunk, onSources) => {
    const token = localStorage.getItem("cp_token");

    const response = await fetch(`${API_URL}/ask/stream`, {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
        ...(token
          ? {
              Authorization: `Bearer ${token}`,
            }
          : {}),
      },

      body: JSON.stringify({
        project_id: projectId,
        question,
      }),
    });

    if (!response.ok) {
      throw new Error("Streaming request failed.");
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();

      if (done) {
        break;
      }

      buffer += decoder.decode(value, {
        stream: true,
      });

      const events = buffer.split("\n\n");

      buffer = events.pop() || "";

      for (const event of events) {
        if (event.startsWith("event: sources\n")) {
          if (onSources) {
            try {
              const data = event
                .split("\n")
                .filter((line) => line.startsWith("data: "))
                .map((line) => line.slice(6))
                .join("\n");
              onSources(JSON.parse(data));
            } catch {
              onSources([]);
            }
          }
        } else if (event.startsWith("data: ")) {
          const chunk = event.replace("data: ", "");
          if (chunk !== "END") {
            onChunk(chunk);
          }
        }
      }
    }
  },
};


export const dependencyApi = {
  affected: (projectId, file) =>
    client
      .get(`/dependencies/${projectId}/affected`, {
        params: { file },
      })
      .then((r) => r.data),

  imports: (projectId, file) =>
    client
      .get(`/dependencies/${projectId}/imports`, {
        params: { file },
      })
      .then((r) => r.data),

  circular: (projectId) =>
    client
      .get(`/dependencies/${projectId}/circular`)
      .then((r) => r.data),
};

export default client;
