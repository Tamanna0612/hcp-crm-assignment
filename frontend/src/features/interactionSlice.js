import { createSlice } from '@reduxjs/toolkit';
const initialState = {
  hcp_name: '', interaction_type: 'Meeting', date: new Date().toISOString().split('T')[0], time: '14:00',
  attendees: [], topics_discussed: '', materials_shared: [], samples_distributed: [], sentiment: 'Neutral',
  outcomes: '', follow_up_actions: '', ai_suggested_followups: ["Schedule follow-up meeting in 2 weeks", "Send OncoBoost Phase III PDF"],
  chatHistory: [{ sender: 'ai', text: 'Log interaction details here...' }], isLoading: false
};
const interactionSlice = createSlice({
  name: 'interaction', initialState,
  reducers: {
    updateField: (state, action) => { state[action.payload.field] = action.payload.value; },
    updateBulk: (state, action) => { return { ...state, ...action.payload, chatHistory: state.chatHistory }; },
    addChat: (state, action) => { state.chatHistory.push(action.payload); },
    setLoading: (state, action) => { state.isLoading = action.payload; }
  }
});
export const { updateField, updateBulk, addChat, setLoading } = interactionSlice.actions;
export default interactionSlice.reducer;