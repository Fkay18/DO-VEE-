// Local development calls Django directly. Netlify proxies /api to Railway.
const isLocalFrontend = ["localhost", "127.0.0.1"].includes(
  window.location.hostname,
);
window.DOVEe_CONFIG = {
  API_BASE_URL: isLocalFrontend
    ? "http://127.0.0.1:8000/api"
    : "/api",
};
