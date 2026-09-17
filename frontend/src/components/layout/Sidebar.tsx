import React from 'react';
import { motion } from 'framer-motion';
import { FiPlus, FiMenu, FiChevronLeft, FiMessageSquare, FiSettings } from 'react-icons/fi';
import { SiGooglegemini } from 'react-icons/si';

interface Session {
  session_id: string;
  preview: string;
  last_updated: string;
}

interface SidebarProps {
  isOpen: boolean;
  setIsOpen: (isOpen: boolean) => void;
  sessions: Session[];
  activeSessionId: string;
  onSelectSession: (id: string) => void;
  onNewResearch: () => void;
  onOpenSettings?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  isOpen,
  setIsOpen,
  sessions,
  activeSessionId,
  onSelectSession,
  onNewResearch,
  onOpenSettings
}) => {
  return (
    <motion.aside
      initial={false}
      animate={{ width: isOpen ? 260 : 64 }}
      className="h-[calc(100vh-64px)] flex-shrink-0 bg-background border-r border-border-primary overflow-hidden flex flex-col transition-all duration-300"
    >
      <div className="p-4 flex items-center justify-between">
        {isOpen && (
          <span className="text-sm font-semibold text-text-muted uppercase tracking-wider flex items-center gap-2">
            <SiGooglegemini className="text-accent" /> Menu
          </span>
        )}
        <button
          onClick={() => setIsOpen(!isOpen)}
          className="p-2 rounded-md hover:bg-card text-text-muted hover:text-text-primary transition-colors"
        >
          {isOpen ? <FiChevronLeft size={20} /> : <FiMenu size={20} />}
        </button>
      </div>

      <div className="px-3 pb-4">
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={onNewResearch}
          className={`w-full flex items-center justify-center gap-2 bg-accent hover:bg-accent/90 text-white rounded-lg py-2.5 transition-colors ${!isOpen && 'px-0'}`}
        >
          <FiPlus size={20} />
          {isOpen && <span className="font-medium">New Research</span>}
        </motion.button>
      </div>

      <div className="flex-1 overflow-y-auto px-3 space-y-1">
        {isOpen && sessions.length > 0 && (
          <div className="text-xs font-semibold text-text-muted uppercase tracking-wider mb-2 mt-4 px-2">
            Recent Chats
          </div>
        )}
        {sessions.map((session) => (
          <div
            key={session.session_id}
            onClick={() => onSelectSession(session.session_id)}
            className={`flex items-center gap-3 px-3 py-2.5 rounded-lg cursor-pointer transition-colors ${activeSessionId === session.session_id ? 'bg-card text-text-primary border-l-2 border-accent' : 'text-text-muted hover:bg-card hover:text-text-primary border-l-2 border-transparent'}`}
          >
            <div className="flex-shrink-0"><FiMessageSquare size={16} /></div>
            {isOpen && <span className="text-sm font-medium truncate">{session.preview}</span>}
          </div>
        ))}
      </div>

      {onOpenSettings && (
        <div className="p-3 border-t border-border-primary">
          <div
            onClick={onOpenSettings}
            className="flex items-center gap-3 px-3 py-2.5 rounded-lg cursor-pointer text-text-muted hover:bg-card hover:text-text-primary transition-colors"
          >
            <div className="flex-shrink-0"><FiSettings size={18} /></div>
            {isOpen && <span className="text-sm font-medium whitespace-nowrap">Settings</span>}
          </div>
        </div>
      )}

    </motion.aside>
  );
};


