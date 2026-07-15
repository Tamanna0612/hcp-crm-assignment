import React, { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { addChat, updateBulk, setLoading } from '../features/interactionSlice';

export default function RightChatPanel() {
  const data = useSelector((state) => state.interaction);
  const dispatch = useDispatch();
  const [msg, setMsg] = useState('');

  const sendChat = async () => {
    if (!msg.trim()) return;
    dispatch(addChat({ sender: 'user', text: msg }));
    setMsg('');
    dispatch(setLoading(true));
    try {
      const res = await fetch('https://fantastic-computing-machine-x5p55rv7w6qv36xpp-8000.app.github.dev/api/chat', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: msg, current_state: data })
      });
      const result = await res.json();
      dispatch(addChat({ sender: 'ai', text: result.reply }));
      if (result.updated_state) dispatch(updateBulk(result.updated_state));
    } catch (e) {
      dispatch(addChat({ sender: 'ai', text: 'Error connecting to LangGraph.' }));
    } finally { dispatch(setLoading(false)); }
  };

  return (
    <div className="w-full lg:w-2/5 glass-panel rounded-3xl p-6 flex flex-col h-[600px] shadow-xl">
      <h3 className="text-sm font-medium text-slate-100 border-b border-slate-700/50 pb-4 mb-4">AI Assistant</h3>
      <div className="flex-1 overflow-y-auto space-y-4 pr-2">
        {data.chatHistory.map((c, i) => (
          <div key={i} className={`flex ${c.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[85%] p-3 rounded-2xl text-sm ${c.sender === 'user' ? 'bg-indigo-600 text-white rounded-br-none' : 'bg-slate-800 text-slate-300 rounded-bl-none'}`}>{c.text}</div>
          </div>
        ))}
      </div>
      <div className="mt-4 pt-4 border-t border-slate-700/50 flex gap-2">
        <input type="text" className="input-field !rounded-2xl" placeholder="Message AI..." value={msg} onChange={e => setMsg(e.target.value)} onKeyDown={e => e.key === 'Enter' && sendChat()} />
        <button onClick={sendChat} className="bg-indigo-500 hover:bg-indigo-400 text-white px-4 py-3 rounded-2xl">Send</button>
      </div>
    </div>
  );
}