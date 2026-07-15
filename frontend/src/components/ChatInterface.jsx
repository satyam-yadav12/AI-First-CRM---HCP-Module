import { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { sendChatMessage, clearChat, fetchInteractions, pushChatMessage } from '../store/store';

const SUGGESTIONS = [
  'Show me the profile for the selected HCP',
  'I just had an in-person meeting. We discussed OncoVax efficacy data and the doctor seemed interested in prescribing for Stage III patients.',
  'Search all interactions where OncoVax was discussed',
  'Schedule a follow-up for interaction #1 next week to share new clinical data',
  'Edit interaction #1 to add CardioShield as a product discussed',
];

export default function ChatInterface() {
  const dispatch = useDispatch();
  const { chat, selectedHcpId } = useSelector((state) => state.interaction);
  const [input, setInput] = useState('');

  const handleSend = (text) => {
    const message = text || input;
    if (!message.trim() || chat.loading) return;

    setInput('');
    dispatch(pushChatMessage({ role: 'user', content: message }));

    dispatch(sendChatMessage({ message, hcpId: selectedHcpId })).then(() => {
      if (selectedHcpId) {
        dispatch(fetchInteractions(selectedHcpId));
      }
    });
  };

  return (
    <div className="chat-container">
      <div className="chat-messages">
        {chat.messages.length === 0 ? (
          <div className="chat-welcome">
            <h3>AI Assistant for HCP Interactions</h3>
            <p>
              Log interactions, search history, get HCP profiles, schedule follow-ups — all through conversation.
            </p>
            <div className="chat-suggestions">
              {SUGGESTIONS.map((s) => (
                <button key={s} className="suggestion-chip" onClick={() => handleSend(s)}>
                  {s.length > 60 ? s.slice(0, 60) + '...' : s}
                </button>
              ))}
            </div>
          </div>
        ) : (
          chat.messages.map((msg, i) => (
            <div key={i} className={`chat-bubble ${msg.role}`}>
              {msg.content}
              {msg.tool_used && <div className="tool-badge">Tool: {msg.tool_used}</div>}
            </div>
          ))
        )}
        {chat.loading && (
          <div className="chat-bubble assistant">
            <span className="loading-dots">Thinking</span>
          </div>
        )}
      </div>
      <div className="chat-input-area">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          placeholder="Describe your HCP interaction or ask the AI assistant..."
          disabled={chat.loading}
        />
        <button className="btn btn-primary" onClick={() => handleSend()} disabled={chat.loading || !input.trim()}>
          Send
        </button>
        <button className="btn btn-secondary" onClick={() => dispatch(clearChat())}>
          Clear
        </button>
      </div>
    </div>
  );
}
