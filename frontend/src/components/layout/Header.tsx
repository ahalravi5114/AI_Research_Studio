import React from 'react';
import { FiSearch, FiDownload, FiSettings, FiMoon, FiSun, FiUser } from 'react-icons/fi';
import { motion } from 'framer-motion';

interface HeaderProps {
  onOpenSettings?: () => void;
  onExport?: () => void;
}

export const Header: React.FC<HeaderProps> = ({ onOpenSettings, onExport }) => {
  const [isDark, setIsDark] = React.useState(true);

  return (
    <header className="sticky top-0 z-40 w-full h-16 glass flex items-center justify-between px-6 border-b border-border-primary">
      <div className="flex items-center gap-4 flex-1">
        <h1 className="text-xl font-bold bg-gradient-to-r from-accent to-accent-secondary bg-clip-text text-transparent">
          AI Research Studio
        </h1>
      </div>
      
      <div className="flex-1 flex justify-center max-w-md hidden md:flex">
        <div className="relative w-full group">
          <FiSearch className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted group-focus-within:text-accent transition-colors" />
          <input 
            type="text" 
            placeholder="Search research, files, or agents..." 
            className="w-full bg-background/50 border border-border-primary rounded-full py-2 pl-10 pr-4 text-sm focus:outline-none focus:border-accent focus:ring-1 focus:ring-accent transition-all glow-border"
          />
        </div>
      </div>

      <div className="flex items-center justify-end gap-3 flex-1">
        {onExport && (
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={onExport}
            title="Export Research Report (.md)"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-card border border-border-primary text-xs font-medium text-text-primary hover:border-accent hover:text-accent transition-colors"
          >
            <FiDownload size={15} />
            <span>Export Report</span>
          </motion.button>
        )}

        {onOpenSettings && (
          <motion.button 
            whileHover={{ scale: 1.05 }} 
            whileTap={{ scale: 0.95 }}
            onClick={onOpenSettings}
            title="Settings & Model Selection"
            className="p-2 rounded-full hover:bg-card text-text-muted hover:text-text-primary transition-colors"
          >
            <FiSettings size={20} />
          </motion.button>
        )}

        <motion.button 
          whileHover={{ scale: 1.05 }} 
          whileTap={{ scale: 0.95 }} 
          onClick={() => setIsDark(!isDark)}
          className="p-2 rounded-full hover:bg-card text-text-muted hover:text-text-primary transition-colors"
        >
          {isDark ? <FiSun size={20} /> : <FiMoon size={20} />}
        </motion.button>

        <motion.button whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }} className="w-9 h-9 rounded-full bg-gradient-to-tr from-accent to-accent-secondary p-[2px]">
          <div className="w-full h-full rounded-full bg-card flex items-center justify-center overflow-hidden">
            <FiUser size={18} className="text-text-muted" />
          </div>
        </motion.button>
      </div>
    </header>
  );
};

