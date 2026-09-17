// documents.ts — Frontend API client for document upload and management (Phase 3 RAG)

import { apiClient } from '../services/apiClient';

export interface UploadResponse {
  message: string;
  session_id: string;
  document_name: string;
  chunks_stored: number;
  file_size_bytes: number;
}

export interface DocumentsListResponse {
  session_id: string;
  documents: string[];
  count: number;
}

export const documentsApi = {
  /**
   * Upload a file (PDF, TXT, DOCX) for a session.
   */
  async uploadDocument(sessionId: string, file: File): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    const response = await apiClient.post<UploadResponse>(
      `/documents/upload/${sessionId}`,
      formData,
    );
    return response.data;
  },

  /**
   * List all documents uploaded for a session.
   */
  async listDocuments(sessionId: string): Promise<DocumentsListResponse> {
    const response = await apiClient.get<DocumentsListResponse>(
      `/documents/${sessionId}`
    );
    return response.data;
  },

  /**
   * Delete a specific document from a session.
   */
  async deleteDocument(sessionId: string, documentName: string): Promise<void> {
    await apiClient.delete(`/documents/${sessionId}/${encodeURIComponent(documentName)}`);
  },

  /**
   * Clear all documents for a session.
   */
  async clearDocuments(sessionId: string): Promise<void> {
    await apiClient.delete(`/documents/${sessionId}`);
  },
};
