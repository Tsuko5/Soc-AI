import axios from "axios";

const BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

const client = axios.create({ baseURL: BASE, timeout: 15000 });

export async function getAlerts({ severity, limit, offset }) {
  const params = { limit, offset };
  if (severity) params.severity = severity;
  const { data } = await client.get("/alerts", { params });
  return data;
}

export async function getStats() {
  const { data } = await client.get("/stats");
  return data;
}

export async function getExport(severity) {
  const { data } = await client.get("/export", {
    params: severity ? { severity } : {},
  });
  return data;
}

export { BASE };
