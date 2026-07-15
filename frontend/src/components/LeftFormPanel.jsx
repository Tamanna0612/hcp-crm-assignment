import React from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { updateField } from '../features/interactionSlice';

export default function LeftFormPanel() {
  const data = useSelector((state) => state.interaction);
  const dispatch = useDispatch();
  const handleUpdate = (field, value) => dispatch(updateField({ field, value }));

  return (
    <div className="w-full lg:w-3/5 glass-panel rounded-3xl p-8 space-y-6 shadow-xl">
      <h2 className="text-lg font-medium text-slate-100 border-b border-slate-700/50 pb-4">Interaction Details</h2>
      <div className="grid grid-cols-2 gap-5">
        <div><label className="block text-xs text-slate-400 mb-2">HCP Name</label><input type="text" className="input-field" placeholder="Search..." value={data.hcp_name} onChange={e => handleUpdate('hcp_name', e.target.value)} /></div>
        <div><label className="block text-xs text-slate-400 mb-2">Type</label><select className="input-field" value={data.interaction_type} onChange={e => handleUpdate('interaction_type', e.target.value)}><option>Meeting</option><option>Call</option></select></div>
      </div>
      <div><label className="block text-xs text-slate-400 mb-2">Topics Discussed</label><textarea rows="3" className="input-field" value={data.topics_discussed} onChange={e => handleUpdate('topics_discussed', e.target.value)} /></div>
      <div>
        <label className="block text-xs text-slate-400 mb-3">Sentiment</label>
        <div className="flex gap-6">
          {['Positive', 'Neutral', 'Negative'].map(s => (
            <label key={s} className="flex gap-2 text-sm text-slate-300"><input type="radio" checked={data.sentiment === s} onChange={() => handleUpdate('sentiment', s)} className="accent-indigo-400" /> {s}</label>
          ))}
        </div>
      </div>
      <div>
        <label className="block text-xs text-slate-400 mb-2">Follow-up</label>
        <textarea rows="2" className="input-field" value={data.follow_up_actions} onChange={e => handleUpdate('follow_up_actions', e.target.value)} />
        <div className="mt-3 space-y-1.5">{data.ai_suggested_followups.map((f, i) => (<div key={i} onClick={() => handleUpdate('follow_up_actions', f)} className="text-sm text-cyan-400 cursor-pointer">+ {f}</div>))}</div>
      </div>
    </div>
  );
}