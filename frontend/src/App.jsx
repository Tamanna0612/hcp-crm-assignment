import React from 'react';
import LeftFormPanel from './components/LeftFormPanel';
import RightChatPanel from './components/RightChatPanel';
export default function App() {
  return (
    <div className="min-h-screen p-6 flex justify-center">
      <div className="w-full max-w-[1200px]">
        <h1 className="text-2xl font-semibold text-white mb-6">Log HCP Interaction</h1>
        <main className="flex flex-col lg:flex-row gap-6"><LeftFormPanel /><RightChatPanel /></main>
      </div>
    </div>
  );
}