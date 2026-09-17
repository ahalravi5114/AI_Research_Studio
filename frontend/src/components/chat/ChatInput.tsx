import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { FiSend } from 'react-icons/fi';

interface ChatInputProps {
  onSend: (message: string) => Promise<void> | void;
  isLoading: boolean;
}

export const ChatInput: React.FC<ChatInputProps> = ({ onSend, isLoading }) => {
  const [text, setText] = useState('');

  const handleSubmit = async () => {
    const trimmedText = text.trim();

    if (!trimmedText || isLoading) {
      return;
    }

    await onSend(trimmedText);
    setText('');
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="w-full max-w-4xl mx-auto p-4">
      <div className="relative glass rounded-2xl glow-border">
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask anything... (Research, code, analyze)"
          className="w-full bg-transparent text-text-primary placeholder:text-text-muted resize-none max-h-48 min-h-[56px] p-4 pr-16 rounded-2xl focus:outline-none"
          rows={1}
        />

        <div className="absolute right-3 top-1/2 -translate-y-1/2 flex items-center gap-2">
          <motion.button
            whileHover={{ scale: isLoading || text.trim().length === 0 ? 1 : 1.1 }}
            whileTap={{ scale: isLoading || text.trim().length === 0 ? 1 : 0.9 }}
            onClick={handleSubmit}
            disabled={isLoading || text.trim().length === 0}
            className={`p-2 rounded-full transition-colors ${text.trim().length > 0 && !isLoading ? 'bg-accent text-white' : 'bg-card text-text-muted'}`}
          >
            <FiSend size={18} />
          </motion.button>
        </div>
      </div>
      <div className="flex justify-end px-2 mt-2">
        <span className="text-xs text-text-muted">{text.length} / 4000</span>
      </div>
    </div>
  );
};
