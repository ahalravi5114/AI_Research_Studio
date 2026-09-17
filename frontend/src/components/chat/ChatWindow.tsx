import React, { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { MessageBubble } from './MessageBubble';

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

interface ChatWindowProps {
  messages: Message[];
  isLoading: boolean;
}

export const ChatWindow: React.FC<ChatWindowProps> = ({ messages, isLoading }) => {
  const endOfMessagesRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    endOfMessagesRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages, isLoading]);

  return (
    <div className="flex-1 overflow-y-auto px-4 py-6 md:px-8 max-w-4xl mx-auto w-full scroll-smooth">
      <div className="space-y-5" aria-live="polite">
        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} />
        ))}

        {isLoading && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex items-start gap-4"
          >
            <div className="w-9 h-9 rounded-full bg-gradient-to-tr from-accent to-accent-secondary flex-shrink-0 flex items-center justify-center text-white font-semibold text-xs shadow-sm">
              AI
            </div>
            <div className="bg-card/60 border border-border-primary rounded-3xl rounded-tl-sm px-5 py-4 max-w-[85%] shadow-sm">
              <div className="flex items-center gap-2 h-5">
                <span className="w-2.5 h-2.5 bg-text-muted rounded-full animate-bounce [animation-delay:-0.3s]" />
                <span className="w-2.5 h-2.5 bg-text-muted rounded-full animate-bounce [animation-delay:-0.15s]" />
                <span className="w-2.5 h-2.5 bg-text-muted rounded-full animate-bounce" />
              </div>
            </div>
          </motion.div>
        )}
      </div>

      <div ref={endOfMessagesRef} className="h-2" />
    </div>
  );
};
