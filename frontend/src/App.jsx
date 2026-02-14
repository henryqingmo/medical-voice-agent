import { useEffect, useMemo, useState } from "react";
import { fetchAppointments, fetchConversations } from "./api";
import "./styles.css";

function App() {
  const [conversations, setConversations] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const [conversationData, appointmentData] = await Promise.all([
          fetchConversations(),
          fetchAppointments(),
        ]);
        setConversations(conversationData);
        setAppointments(appointmentData);
      } catch (err) {
        setError(err.message || "Failed to load dashboard data");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, []);

  const metrics = useMemo(() => {
    const triaged = conversations.filter((item) => item.status === "triaged").length;
    const scheduled = conversations.filter((item) => item.status === "scheduled").length;
    return {
      totalConversations: conversations.length,
      triaged,
      scheduled,
      totalAppointments: appointments.length,
    };
  }, [conversations, appointments]);

  if (loading) return <div className="page"><p>Loading dashboard...</p></div>;
  if (error) return <div className="page"><p className="error">{error}</p></div>;

  return (
    <div className="page">
      <header>
        <h1>Medical Voice Agent</h1>
        <p>Appointment triage and scheduling dashboard</p>
      </header>

      <section className="cards">
        <article className="card"><h2>Total Conversations</h2><p>{metrics.totalConversations}</p></article>
        <article className="card"><h2>Triaged</h2><p>{metrics.triaged}</p></article>
        <article className="card"><h2>Scheduled</h2><p>{metrics.scheduled}</p></article>
        <article className="card"><h2>Total Appointments</h2><p>{metrics.totalAppointments}</p></article>
      </section>

      <section className="table-wrap">
        <h2>Recent Conversations</h2>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Status</th>
              <th>Primary Symptom</th>
              <th>Updated</th>
            </tr>
          </thead>
          <tbody>
            {conversations.map((conv) => (
              <tr key={conv.id}>
                <td>{conv.id.slice(0, 8)}...</td>
                <td>{conv.status}</td>
                <td>{conv.collected_data?.primary_symptom || "-"}</td>
                <td>{new Date(conv.updated_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="table-wrap">
        <h2>Appointments</h2>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Conversation</th>
              <th>Urgency</th>
              <th>Scheduled</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {appointments.map((appointment) => (
              <tr key={appointment.id}>
                <td>{appointment.id}</td>
                <td>{appointment.conversation_id.slice(0, 8)}...</td>
                <td>{appointment.urgency}</td>
                <td>{new Date(appointment.scheduled_for).toLocaleString()}</td>
                <td>{appointment.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}

export default App;
