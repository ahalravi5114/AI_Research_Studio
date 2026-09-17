import React, { useState } from 'react';
import { motion } from 'framer-motion';
import ReactMarkdown, { type Components } from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { FiCopy, FiRefreshCcw, FiUser } from 'react-icons/fi';
import { SiGooglegemini } from 'react-icons/si';
import type { Message } from './ChatWindow';

export const MessageBubble: React.FC<{ message: Message }> = ({ message }) => {
  const isAI = message.role === 'assistant';
  const [copiedBlockId, setCopiedBlockId] = useState<string | null>(null);

  const copyCode = async (blockId: string, text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedBlockId(blockId);
      window.setTimeout(() => setCopiedBlockId(null), 1500);
    } catch (error) {
      console.error('Failed to copy code block:', error);
    }
  };

  const markdownComponents: Components = {
    a: ({ ...props }) => (
      <a
        {...props}
        className="text-accent underline decoration-accent/50 underline-offset-2 hover:decoration-accent transition-colors"
        target="_blank"
        rel="noopener noreferrer"
      />
    ),
    p: ({ children }) => <p className="mb-3 last:mb-0">{children}</p>,
    ul: ({ children }) => <ul className="list-disc pl-5 space-y-2 mb-3">{children}</ul>,
    ol: ({ children }) => <ol className="list-decimal pl-5 space-y-2 mb-3">{children}</ol>,
    li: ({ children }) => <li className="leading-7">{children}</li>,
    h1: ({ children }) => <h1 className="text-xl font-semibold mt-2 mb-3">{children}</h1>,
    h2: ({ children }) => <h2 className="text-lg font-semibold mt-2 mb-2">{children}</h2>,
    h3: ({ children }) => <h3 className="text-base font-semibold mt-2 mb-2">{children}</h3>,
    blockquote: ({ children }) => (
      <blockquote className="border-l-2 border-accent/40 pl-4 italic text-text-muted my-3">
        {children}
      </blockquote>
    ),
    table: ({ children }) => (
      <div className="overflow-x-auto my-4">
        <table className="min-w-full border-collapse rounded-xl overflow-hidden border border-border-primary text-sm">
          {children}
        </table>
      </div>
    ),
    th: ({ children }) => <th className="border border-border-primary bg-card/70 px-3 py-2 text-left">{children}</th>,
    td: ({ children }) => <td className="border border-border-primary px-3 py-2">{children}</td>,
    code: ({ className, children }) => {
      const content = Array.isArray(children) ? children.join('') : String(children);
      const match = /language-(\w+)/.exec(className || '');
      const language = match ? match[1] : 'text';
      const blockId = `${message.id}-${language}-${content.slice(0, 20)}`;
      const isInline = typeof className === 'undefined' && !String(content).includes('\n');

      if (isInline) {
        return <code className="rounded bg-card/70 px-1.5 py-0.5 text-[0.9em] text-accent">{children}</code>;
      }

      return (
        <div className="my-4 overflow-hidden rounded-xl border border-border-primary bg-[#0f172a]">
          <div className="flex items-center justify-between border-b border-border-primary/70 bg-card/70 px-3 py-2 text-[11px] uppercase tracking-wide text-text-muted">
            <span>{language}</span>
            <button
              type="button"
              onClick={() => copyCode(blockId, content)}
              className="flex items-center gap-1 rounded-md border border-border-primary bg-card px-2 py-1 text-[11px] text-text-primary transition-colors hover:border-accent hover:text-accent"
            >
              <FiCopy size={12} />
              {copiedBlockId === blockId ? 'Copied!' : 'Copy'}
            </button>
          </div>
          <SyntaxHighlighter
            language={language}
            style={oneDark as never}
            customStyle={{ margin: 0, padding: '1rem', background: 'transparent', fontSize: '0.875rem' }}
            showLineNumbers={false}
            wrapLongLines
          >
            {content}
          </SyntaxHighlighter>
        </div>
      );
    },
    pre: ({ children }) => <>{children}</>,
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className={`flex items-start gap-3 md:gap-4 ${isAI ? '' : 'flex-row-reverse'}`}
    >
      <div className={`w-9 h-9 rounded-full flex-shrink-0 flex items-center justify-center shadow-sm ${isAI ? 'bg-gradient-to-tr from-accent to-accent-secondary text-white' : 'bg-card border border-border-primary text-text-muted'}`}>
        {isAI ? <SiGooglegemini size={16} /> : <FiUser size={16} />}
      </div>

      <div className={`group relative max-w-[90%] md:max-w-[85%] border border-border-primary ${isAI ? 'bg-card/60 rounded-3xl rounded-tl-sm' : 'bg-accent/10 rounded-3xl rounded-tr-sm'} px-4 py-3 md:px-5 md:py-4 shadow-sm`}>
        {isAI ? (
          <div className="prose prose-invert max-w-none text-sm md:text-[15px] leading-7 text-text-primary">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={markdownComponents}
            >
              {message.content}
            </ReactMarkdown>
          </div>
        ) : (
          <div className="whitespace-pre-wrap break-words text-sm md:text-[15px] leading-7 text-text-primary">
            {message.content}
          </div>
        )}

        {isAI && (
          <div className="absolute -bottom-3 right-2 flex gap-1 opacity-0 transition-opacity group-hover:opacity-100">
            <button
              type="button"
              className="rounded-lg border border-border-primary bg-card/80 p-1.5 text-text-muted shadow-sm transition-colors hover:border-accent hover:text-accent"
            >
              <FiCopy size={12} />
            </button>
            <button
              type="button"
              className="rounded-lg border border-border-primary bg-card/80 p-1.5 text-text-muted shadow-sm transition-colors hover:border-accent hover:text-accent"
            >
              <FiRefreshCcw size={12} />
            </button>
          </div>
        )}
      </div>
    </motion.div>
  );
};
