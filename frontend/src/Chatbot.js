import React, { useState } from 'react';

export default function Chatbot() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const userId = 'user_123';

  const containerStyle = { border: '1px solid #ddd', padding: 12, height: 400, overflow: 'auto', background: '#fafafa' };
  const bubbleUser = { display: 'inline-block', padding: '8px 12px', borderRadius: 8, background: '#cfe9ff' };
  const bubbleAgent = { display: 'inline-block', padding: '8px 12px', borderRadius: 8, background: '#fff' };

  async function sendMessage() {
    if (!input.trim()) return;
    const text = input.trim();
    setMessages((m) => [...m, { role: 'user', text }]);
    setInput('');

    try {
      const resp = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_id: userId, message: text }),
      });
      const data = await resp.json();
      if (data && data.response) {
        const m = data.response.messages || [];
        setMessages((prev) => [...prev, ...m.map((x) => ({ role: x.role, text: x.text }))]);
      }
    } catch (err) {
      // If backend is unreachable, provide a friendly local demo response so UI remains usable.
      const demoMsgs = [];
      const m = text.match(/(\d[\d,]*)/);
      if (m) {
        const amt = parseInt(m[1].replace(/,/g, ''), 10);
        demoMsgs.push({ role: 'assistant', text: `I can show demo offers for ₹${amt.toLocaleString()}.` });
        const monthsList = [12, 36, 60];
        monthsList.forEach((months) => {
          const emi = calculateEmi(amt, 12.0, months);
          demoMsgs.push({ role: 'assistant', text: `${months} months @ 12% — EMI ₹${Math.round(emi)}` });
        });
      } else {
        demoMsgs.push({ role: 'assistant', text: "Demo mode: I couldn't reach the backend. Try asking for a loan amount like 'I need 250000'." });
      }
      setMessages((m) => [...m, ...demoMsgs]);
    }
  }

  function calculateEmi(principal, annualRatePercent, months) {
    const r = annualRatePercent / 100 / 12;
    if (r === 0) return principal / months;
    const n = months;
    const emi = (principal * r * Math.pow(1 + r, n)) / (Math.pow(1 + r, n) - 1);
    return emi;
  }

  return (
    <div>
      <div style={containerStyle}>
        {messages.map((m, i) => {
          const bubbleStyle = m.role === 'user' ? bubbleUser : bubbleAgent;
          return (
            <div key={i} style={{ textAlign: m.role === 'user' ? 'right' : 'left', margin: '8px 0' }}>
              <div style={bubbleStyle}>{m.text}</div>
            </div>
          );
        })}
      </div>
      <div style={{ marginTop: 8, display: 'flex' }}>
        <input value={input} onChange={(e) => setInput(e.target.value)} onKeyDown={(e)=>{ if(e.key==='Enter'){ sendMessage(); } }} style={{ flex: 1, padding: 8 }} placeholder="Type your message..." />
        <button onClick={sendMessage} style={{ marginLeft: 8, padding: '8px 12px' }}>Send</button>
      </div>
    </div>
  );
}

