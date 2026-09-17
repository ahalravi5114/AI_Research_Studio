import { useCallback, useState } from 'react';
import { clearConversation, sendMessage, getHistory, getSessions } from '../api/chat';
import type { Message } from '../types/chat';

// Custom hook that manages chat state and chat-related API calls.
export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [sessions, setSessions] = useState<{ session_id: string; preview: string; last_updated: string }[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleLoadHistory = useCallback(async (sessionId: string) => {
    setLoading(true);
    try {
      const history = await getHistory(sessionId);
      if (history && (history as any).messages) {
        const mapped = (history as any).messages.map((m: any) => ({
          id: crypto.randomUUID(),
          role: m.role,
          content: m.content,
          timestamp: new Date(m.timestamp),
        }));
        setMessages(mapped);
      } else {
        setMessages([]);
      }
    } catch (err) {
      console.error('Failed to load history:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleFetchSessions = useCallback(async () => {
    try {
      const result = await getSessions();
      setSessions(result.sessions || []);
    } catch (err) {
      console.error('Failed to fetch sessions:', err);
    }
  }, []);

  // Send a new message and append the assistant response to the chat state.
  const handleSendMessage = useCallback(async (content: string, sessionId: string) => {
    setLoading(true);
    setError(null);

    try {
      const userMessage: Message = {
        id: crypto.randomUUID(),
        role: 'user',
        content,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, userMessage]);

      const response = await sendMessage({ session_id: sessionId, message: content });

      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: response.response,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
      handleFetchSessions(); // Refresh sessions list after sending a message
    } catch (err: any) {
      console.error(err);

      // Extract the most useful error message from the response
      const serverDetail = err?.response?.data?.detail;
      let errorText: string;

      if (typeof serverDetail === 'string' && serverDetail.length < 300) {
        // Short, clean server-side message — show as-is
        errorText = serverDetail;
      } else if (err?.response?.status === 503) {
        errorText = 'The service is temporarily unavailable (rate limit reached). Please wait a moment and try again.';
      } else if (err?.response?.status === 413) {
        errorText = 'The request was too large. Please try a shorter message.';
      } else {
        errorText = 'Something went wrong while processing your request. Please try again.';
      }

      // Push a friendly assistant error bubble instead of raw text
      const errorMessage: Message = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: `⚠️ ${errorText}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
      setError(errorText);
    } finally {
      setLoading(false);
    }
  }, [handleFetchSessions]);

  // Clear the local chat state and reset the server-side conversation if needed.
  const handleClearConversation = useCallback(async (sessionId: string) => {
    setLoading(true);
    setError(null);

    try {
      await clearConversation(sessionId);
      setMessages([]);
      handleFetchSessions(); // Refresh sessions list
    } catch (err) {
      setError('Failed to clear conversation.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [handleFetchSessions]);

  return {
    messages,
    sessions,
    loading,
    error,
    sendMessage: handleSendMessage,
    clearConversation: handleClearConversation,
    loadHistory: handleLoadHistory,
    fetchSessions: handleFetchSessions,
  };
}
