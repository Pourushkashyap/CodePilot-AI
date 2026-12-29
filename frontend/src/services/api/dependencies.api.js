import client from "./client.js";

export const dependencyApi = {
  affected: (projectId, file, signal) =>
    client
      .get(`/dependencies/${projectId}/affected`, { params: { file }, signal })
      .then((r) => r.data),

  imports: (projectId, file, signal) =>
    client
      .get(`/dependencies/${projectId}/imports`, { params: { file }, signal })
      .then((r) => r.data),

  circular: (projectId, signal) =>
    client.get(`/dependencies/${projectId}/circular`, { signal }).then((r) => r.data),
};
