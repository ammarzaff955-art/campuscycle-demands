export const API = import.meta.env.DEV
  ? "/api"
  : import.meta.env.VITE_API_URL || "https://campuscycle-demands.onrender.com";
