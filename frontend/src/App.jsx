import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import "./App.css";
import ChatInterface from "./components/ChatInterface";
import {
  clearError,
  clearSuccess,
  fetchHcps,
  fetchInteractions,
  resetForm,
  setSelectedHcp,
  submitInteraction,
} from "./store/store";

function App() {
  const dispatch = useDispatch();
  const {
    hcps,
    selectedHcpId,
    interactions,
    form,
    loading,
    error,
    successMessage,
  } = useSelector((state) => state.interaction);

  useEffect(() => {
    dispatch(fetchHcps());
  }, [dispatch]);

  useEffect(() => {
    if (selectedHcpId) {
      dispatch(fetchInteractions(selectedHcpId));
    }
  }, [dispatch, selectedHcpId]);

  const selectedHcp = hcps.find((h) => h.id === selectedHcpId);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!selectedHcpId) return;

    dispatch(
      submitInteraction({
        hcp_id: selectedHcpId,
        interaction_type: form.interaction_type,
        interaction_date: new Date(form.interaction_date).toISOString(),
        products_discussed: form.products_discussed,
        key_topics: form.key_topics,
        outcome: form.outcome,
        follow_up_date: form.follow_up_date
          ? new Date(form.follow_up_date).toISOString()
          : null,
        follow_up_notes: form.follow_up_notes,
        raw_notes: form.raw_notes,
        logged_via: "form",
      }),
    ).then((result) => {
      if (result.meta.requestStatus === "fulfilled") {
        dispatch(resetForm());
        dispatch(fetchInteractions(selectedHcpId));
      }
    });
  };

  return (
    <div>
      <header className="header">
        <div className="header-brand">
          <div className="header-logo">Rx</div>
          <div>
            <h1>AI-First CRM</h1>
            <p>HCP Interaction Module</p>
          </div>
        </div>
        {selectedHcp && (
          <div style={{ textAlign: "right" }}>
            <div style={{ fontWeight: 600, fontSize: 14 }}>
              {selectedHcp.name}
            </div>
            <div style={{ fontSize: 12, color: "var(--text-secondary)" }}>
              {selectedHcp.specialty} · {selectedHcp.institution}
            </div>
          </div>
        )}
      </header>

      <div className="main-layout">
        <aside className="sidebar">
          <div className="section-title">Healthcare Professionals</div>
          {hcps.map((hcp) => (
            <div
              key={hcp.id}
              className={`hcp-card ${selectedHcpId === hcp.id ? "active" : ""}`}
              onClick={() => dispatch(setSelectedHcp(hcp.id))}
            >
              <h3>{hcp.name}</h3>
              <p>{hcp.specialty}</p>
              <p>{hcp.institution}</p>
            </div>
          ))}
        </aside>

        <main className="content">
          <h2 style={{ fontSize: 22, fontWeight: 700, marginBottom: 4 }}>
            Log Interaction
          </h2>
          <p
            style={{
              color: "var(--text-secondary)",
              fontSize: 14,
              marginBottom: 20,
            }}
          >
            The AI assistant populates the interaction form from conversation.
            Manual entry is disabled.
          </p>

          {error && (
            <div className="alert alert-error">
              {error}
              <button
                onClick={() => dispatch(clearError())}
                style={{
                  marginLeft: 8,
                  border: "none",
                  background: "none",
                  cursor: "pointer",
                }}
              >
                ✕
              </button>
            </div>
          )}
          {successMessage && (
            <div className="alert alert-success">
              {successMessage}
              <button
                onClick={() => dispatch(clearSuccess())}
                style={{
                  marginLeft: 8,
                  border: "none",
                  background: "none",
                  cursor: "pointer",
                }}
              >
                ✕
              </button>
            </div>
          )}

          <div className="workspace-panels">
            <section className="form-panel">
              <div className="panel-header">
                <h3>Interaction Details</h3>
                <span className="panel-note">Filled by AI chat</span>
              </div>
              <form onSubmit={handleSubmit}>
                <div className="form-grid">
                  <div className="form-group">
                    <label>Interaction Type</label>
                    <select value={form.interaction_type} disabled>
                      <option>In-Person</option>
                      <option>Virtual</option>
                      <option>Phone</option>
                      <option>Email</option>
                      <option>Conference</option>
                    </select>
                  </div>
                  <div className="form-group">
                    <label>Interaction Date & Time</label>
                    <input
                      type="datetime-local"
                      value={form.interaction_date}
                      readOnly
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label>Products Discussed</label>
                    <input
                      type="text"
                      placeholder="e.g. OncoVax, CardioShield"
                      value={form.products_discussed}
                      readOnly
                    />
                  </div>
                  <div className="form-group">
                    <label>Key Topics</label>
                    <input
                      type="text"
                      placeholder="e.g. Efficacy data, dosing, side effects"
                      value={form.key_topics}
                      readOnly
                    />
                  </div>
                  <div className="form-group full-width">
                    <label>Raw Notes</label>
                    <textarea
                      placeholder="AI will populate this from conversation."
                      value={form.raw_notes}
                      readOnly
                    />
                  </div>
                  <div className="form-group full-width">
                    <label>Outcome</label>
                    <textarea
                      placeholder="What was the result of this interaction?"
                      value={form.outcome}
                      readOnly
                    />
                  </div>
                  <div className="form-group">
                    <label>Follow-up Date</label>
                    <input
                      type="datetime-local"
                      value={form.follow_up_date}
                      readOnly
                    />
                  </div>
                  <div className="form-group">
                    <label>Follow-up Notes</label>
                    <input
                      type="text"
                      placeholder="Next steps or reminders"
                      value={form.follow_up_notes}
                      readOnly
                    />
                  </div>
                </div>
                <div className="form-actions">
                  <button
                    type="submit"
                    className="btn btn-primary"
                    disabled={loading || !selectedHcpId}
                  >
                    {loading ? "Logging..." : "Log Interaction"}
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={() => dispatch(resetForm())}
                  >
                    Reset
                  </button>
                </div>
              </form>
            </section>
            <section className="chat-panel">
              <div className="panel-header">
                <h3>AI Assistant</h3>
                <span className="panel-note">Use chat to drive the form</span>
              </div>
              <ChatInterface />
            </section>
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;
