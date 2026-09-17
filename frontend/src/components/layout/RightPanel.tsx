import React from 'react';
import { motion } from 'framer-motion';
import { FiCpu, FiChevronRight } from 'react-icons/fi';
import { DocumentUpload } from '../chat/DocumentUpload';


interface RightPanelProps {
  isOpen: boolean;
  setIsOpen: (isOpen: boolean) => void;
  sessionId: string;
}

export const RightPanel: React.FC<RightPanelProps> = ({ isOpen, setIsOpen, sessionId }) => {
  return (
    <motion.aside
      initial={false}
      animate={{ width: isOpen ? 300 : 0, opacity: isOpen ? 1 : 0 }}
      className="h-[calc(100vh-64px)] flex-shrink-0 bg-background border-l border-border-primary overflow-hidden flex flex-col"
    >
      <div className="p-4 border-b border-border-primary flex items-center justify-between">
        <span className="text-sm font-semibold text-text-primary uppercase tracking-wider">Context</span>
        <button onClick={() => setIsOpen(false)} className="p-1 rounded hover:bg-card text-text-muted transition-colors">
          <FiChevronRight size={18} />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-6">

        {/* Phase 3 — Live Document Upload */}
        <div className="space-y-3">
          <DocumentUpload sessionId={sessionId} />
        </div>

        <div className="border-t border-border/40 pt-4 space-y-4">

          <Section title="Agent Status" icon={<FiCpu className="text-accent" />}>
            <div className="space-y-2">
              <div className="flex items-center justify-between text-sm">
                <span className="text-text-muted">Web Search</span>
                <span className="text-success flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-success"></span> Ready
                </span>
              </div>
              <div className="flex items-center justify-between text-sm">
                <span className="text-text-muted">RAG Agent</span>
                <span className="text-success flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-success"></span> Ready
                </span>
              </div>
              <div className="flex items-center justify-between text-sm">
                <span className="text-text-muted">Calculator</span>
                <span className="text-success flex items-center gap-1">
                  <span className="w-2 h-2 rounded-full bg-success"></span> Ready
                </span>
              </div>
            </div>
          </Section>

        </div>
      </div>
    </motion.aside>
  );
};

const Section = ({ title, icon, children }: { title: string; icon: React.ReactNode; children: React.ReactNode }) => (
  <div className="space-y-3">
    <h3 className="text-sm font-medium flex items-center gap-2 text-text-primary">
      {icon} {title}
    </h3>
    {children}
  </div>
);
