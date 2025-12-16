import React from 'react';
import ChatInterface from './components/ChatInterface';
import { LayoutDashboard } from 'lucide-react';

function App() {
  return (
    <div className="h-screen w-full bg-black text-white relative flex flex-col font-sans overflow-hidden">
      {/* Background Layer - Forced to back */}
      <div className="fixed inset-0 z-0 pointer-events-none">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,_var(--tw-gradient-stops))] from-indigo-900/20 via-black to-black"></div>
      </div>

      {/* Header - Fixed Height, No Border */}
      <header className="flex-none h-16 flex items-center justify-between px-6 z-50 bg-black/20 backdrop-blur-md">
        <div className="flex items-center gap-3">
          <div className="p-1.5 rounded-lg bg-indigo-600">
            <LayoutDashboard size={18} className="text-white" />
          </div>
          <span className="font-semibold tracking-wide text-white">
            Nexora Sales <span className="text-indigo-400">AI</span>
          </span>
        </div>
      </header>

      {/* Main Content - Flex Grow */}
      <main className="flex-1 flex flex-col relative z-10 overflow-hidden">
        <ChatInterface />
      </main>
    </div>
  );
}

export default App;
