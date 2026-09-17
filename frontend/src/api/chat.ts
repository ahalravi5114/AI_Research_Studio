import { apiClient } from '../services/apiClient';
import type { ChatRequest, ChatResponse } from '../types/chat';

// Chat API service for communicating with the backend.
export const chatApi = {
  async sendMessage(payload: ChatRequest): Promise<ChatResponse> {
    const response = await apiClient.post<ChatResponse>('/chat', payload);
    return response.data;
  },

  async getHistory(sessionId: string): Promise<ChatResponse[]> {
    const response = await apiClient.get<ChatResponse[]>(`/chat/${sessionId}/history`);
    return response.data;
  },

  async clearConversation(sessionId: string): Promise<{ success: boolean }> {
    const response = await apiClient.delete<{ success: boolean }>(`/chat/${sessionId}`);
    return response.data;
  },

  async getSessions(): Promise<{ sessions: { session_id: string; preview: string; last_updated: string }[] }> {
    const response = await apiClient.get<{ sessions: { session_id: string; preview: string; last_updated: string }[] }>('/chat/sessions');
    return response.data;
  },

  async exportResearch(sessionId: string, format: 'markdown' | 'json' = 'markdown'): Promise<void> {
    const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
    const exportUrl = `${baseUrl}/chat/${sessionId}/export?format=${format}`;
    window.open(exportUrl, '_blank');
  }
};

export const sendMessage = chatApi.sendMessage;
export const getHistory = chatApi.getHistory;
export const clearConversation = chatApi.clearConversation;
export const getSessions = chatApi.getSessions;
export const exportResearch = chatApi.exportResearch;

