// API Configuration
// In production (Vercel), use the Render backend URL.
// In development, use localhost.
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || (typeof window !== "undefined" && window.location.hostname !== "localhost" && window.location.hostname !== "127.0.0.1"
    ? "https://nexus-multi-ai-research-agent.onrender.com"
    : "http://127.0.0.1:8000");

export default API_BASE_URL;
