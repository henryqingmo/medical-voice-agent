const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

export async function fetchConversations() {
  const res = await fetch(`${API_BASE}/admin/conversations`);
  if (!res.ok) throw new Error("Failed to fetch conversations");
  return res.json();
}

export async function fetchAppointments() {
  const res = await fetch(`${API_BASE}/admin/appointments`);
  if (!res.ok) throw new Error("Failed to fetch appointments");
  return res.json();
}
