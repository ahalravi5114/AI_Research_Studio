import { useState, useEffect } from 'react';
import { Header } from './components/layout/Header';
import { Sidebar } from './components/layout/Sidebar';
import { RightPanel } from './components/layout/RightPanel';
import { LandingScreen } from './components/LandingScreen';
import { ChatWindow } from './components/chat/ChatWindow';
import { ChatInput } from './components/chat/ChatInput';
import { SettingsModal } from './components/modals/SettingsModal';
import { useChat } from './hooks/useChat';
import { exportResearch } from './api/chat';

function App() {
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [isRightPanelOpen, setIsRightPanelOpen] = useState(true);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [sessionId, setSessionId] = useState('default-session');

  const {
    messages,
    sessions,
    loading,
    sendMessage,
    loadHistory,
    fetchSessions
  } = useChat();

  // Load history when session ID changes
  useEffect(() => {
    loadHistory(sessionId);
  }, [sessionId, loadHistory]);

  // Fetch all sessions on mount
  useEffect(() => {
    fetchSessions();
  }, [fetchSessions]);

  const handleNewResearch = () => {
    // Generate a new unique session ID
    setSessionId(`session-${Date.now()}`);
  };

  const handleExport = () => {
    exportResearch(sessionId, 'markdown');
  };

  const hasStartedChat = messages.length > 0;

  return (
    <div className="flex flex-col h-screen bg-background text-text-primary overflow-hidden">
      <Header
        onOpenSettings={() => setIsSettingsOpen(true)}
        onExport={hasStartedChat ? handleExport : undefined}
      />

      <div className="flex flex-1 overflow-hidden">
        <Sidebar
          isOpen={isSidebarOpen}
          setIsOpen={setIsSidebarOpen}
          sessions={sessions}
          activeSessionId={sessionId}
          onSelectSession={setSessionId}
          onNewResearch={handleNewResearch}
          onOpenSettings={() => setIsSettingsOpen(true)}
        />

        <main className="flex-1 flex flex-col min-w-0 relative bg-gradient-to-b from-background to-background/95">
          {!hasStartedChat ? (
            <div className="flex-1 flex flex-col pb-24 overflow-y-auto">
              <LandingScreen onPromptSelect={(prompt) => sendMessage(prompt, sessionId)} />
              <div className="absolute inset-x-0 bottom-0 p-4 bg-gradient-to-t from-background via-background to-transparent z-10 flex justify-center pb-8 pt-20">
                <div className="w-full">
                  <ChatInput
                    onSend={(message) => sendMessage(message, sessionId)}
                    isLoading={loading}
                  />
                </div>
              </div>
            </div>
          ) : (
            <>
              <ChatWindow messages={messages} isLoading={loading} />
              <div className="p-4 bg-gradient-to-t from-background via-background to-transparent z-10">
                <ChatInput
                  onSend={(message) => sendMessage(message, sessionId)}
                  isLoading={loading}
                />
              </div>
            </>
          )}
        </main>

        <RightPanel isOpen={isRightPanelOpen} setIsOpen={setIsRightPanelOpen} sessionId={sessionId} />
      </div>

      {/* Phase 5 Settings Modal */}
      <SettingsModal isOpen={isSettingsOpen} onClose={() => setIsSettingsOpen(false)} />
    </div>
  );
}

export default App;


