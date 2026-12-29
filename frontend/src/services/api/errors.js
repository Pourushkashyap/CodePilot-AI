/** Normalize FastAPI/axios/fetch errors into a displayable message. */
export function toUserMessage(error, fallback = "Something went wrong. Please try again.") {
  const detail = error?.response?.data?.detail;
  if (typeof detail === "string" && detail.trim()) return detail;
  if (typeof error?.message === "string" && error.message.trim()) return error.message;
  return fallback;
}

export function isAbortError(error) {
  return error?.name === "AbortError";
}
