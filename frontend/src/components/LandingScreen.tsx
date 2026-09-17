import React from 'react';
import { motion } from 'framer-motion';
import { FiGlobe, FiDatabase, FiCode } from 'react-icons/fi';
import { SiGooglegemini } from 'react-icons/si';


interface LandingScreenProps {
  onPromptSelect?: (prompt: string) => void;
}

const features = [
  { icon: <FiGlobe size={24} />, title: 'Web Search', description: 'Deep search across the web with real-time synthesized answers.', prompt: 'What are the latest developments in AI?' },
  { icon: <FiDatabase size={24} />, title: 'RAG Assistant', description: 'Query your custom knowledge base with precision.', prompt: 'Can you summarize the documents I just uploaded?' },
  { icon: <FiCode size={24} />, title: 'Calculator & Tools', description: 'Perform complex calculations and dynamic tasks.', prompt: 'Calculate 15% of 2400 and explain how you did it.' }
];

const techStack = ['Gemini/Groq', 'LangChain', 'FastAPI', 'React', 'ChromaDB', 'Multi-Agent Ready'];

export const LandingScreen: React.FC<LandingScreenProps> = ({ onPromptSelect }) => {
  return (
    <div className="flex-1 flex flex-col items-center justify-center p-8 overflow-y-auto w-full max-w-6xl mx-auto">
      <motion.div 
        initial={{ scale: 0.8, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.5 }}
        className="w-24 h-24 rounded-3xl bg-gradient-to-tr from-accent to-accent-secondary flex items-center justify-center mb-8 shadow-[0_0_40px_rgba(99,102,241,0.4)]"
      >
        <SiGooglegemini size={48} className="text-white" />
      </motion.div>
      
      <motion.h1 
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.1 }}
        className="text-4xl md:text-5xl font-bold mb-4 text-center text-text-primary"
      >
        Welcome to AI Research Studio
      </motion.h1>
      
      <motion.p 
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.2 }}
        className="text-lg md:text-xl text-text-muted mb-12 text-center max-w-2xl"
      >
        Research, Analyze and Discover with AI Agents
      </motion.p>

      <motion.div 
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.3 }}
        className="grid grid-cols-1 md:grid-cols-3 gap-6 w-full max-w-5xl mb-12"
      >
        {features.map((feature, i) => (
          <motion.div 
            key={i}
            whileHover={{ y: -5, scale: 1.02 }}
            onClick={() => onPromptSelect?.(feature.prompt)}
            className="glass p-6 rounded-2xl cursor-pointer group hover:border-accent transition-all duration-300"
          >
            <div className="w-12 h-12 rounded-lg bg-card border border-border-primary flex items-center justify-center mb-4 text-text-muted group-hover:text-accent group-hover:border-accent transition-colors">
              {feature.icon}
            </div>
            <h3 className="text-lg font-semibold text-text-primary mb-2">{feature.title}</h3>
            <p className="text-sm text-text-muted">{feature.description}</p>
          </motion.div>
        ))}
      </motion.div>

      <motion.div 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
        className="flex flex-wrap justify-center gap-3 max-w-3xl"
      >
        {techStack.map((tech, i) => (
          <span key={i} className="px-3 py-1.5 rounded-full border border-border-primary bg-card/50 text-xs font-medium text-text-muted hover:text-text-primary hover:border-text-muted transition-colors cursor-default">
            {tech}
          </span>
        ))}
      </motion.div>
    </div>
  );
};
