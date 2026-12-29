import client from "./client.js";

export const authApi = {
  register: (email, password) =>
    client.post("/register", { email, password }).then((r) => r.data),

  login: (email, password) =>
    client.post("/login", { email, password }).then((r) => r.data),
};
