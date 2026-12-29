// Single home for auth persistence. Keys preserved from the previous frontend
// (cp_token / cp_email / cp_user_id) so existing sessions keep working.

const KEYS = {
  token: "cp_token",
  email: "cp_email",
  userId: "cp_user_id",
};

export const tokenStorage = {
  getToken() {
    return localStorage.getItem(KEYS.token);
  },

  getUser() {
    const email = localStorage.getItem(KEYS.email);
    const userId = localStorage.getItem(KEYS.userId);
    const token = localStorage.getItem(KEYS.token);
    return email && userId && token ? { email, userId } : null;
  },

  saveSession({ access_token, email, user_id }) {
    if (access_token) localStorage.setItem(KEYS.token, access_token);
    if (email) localStorage.setItem(KEYS.email, email);
    if (user_id) localStorage.setItem(KEYS.userId, user_id);
  },

  clear() {
    localStorage.removeItem(KEYS.token);
    localStorage.removeItem(KEYS.email);
    localStorage.removeItem(KEYS.userId);
    // Legacy key removed by the old client on 401; clean it if present.
    localStorage.removeItem("cp_user");
  },
};

export const LAST_PROJECT_KEY = "cp_last_project_id";

export const lastProjectStorage = {
  get() {
    return localStorage.getItem(LAST_PROJECT_KEY);
  },
  set(projectId) {
    if (projectId) localStorage.setItem(LAST_PROJECT_KEY, projectId);
  },
};
