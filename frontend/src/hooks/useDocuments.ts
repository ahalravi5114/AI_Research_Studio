// useDocuments.ts — Custom hook for document upload and management state (Phase 3 RAG)

import { useCallback, useState } from 'react';
import { documentsApi } from '../api/documents';

export interface UploadedDocument {
  name: string;
  uploadedAt: Date;
}

export function useDocuments(sessionId: string) {
  const [documents, setDocuments] = useState<UploadedDocument[]>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [uploadSuccess, setUploadSuccess] = useState<string | null>(null);

  /**
   * Upload a file and refresh the document list.
   */
  const uploadDocument = useCallback(
    async (file: File) => {
      setUploading(true);
      setUploadError(null);
      setUploadSuccess(null);

      try {
        const result = await documentsApi.uploadDocument(sessionId, file);
        setUploadSuccess(
          `"${result.document_name}" uploaded — ${result.chunks_stored} chunks indexed.`
        );
        // Refresh the documents list
        await refreshDocuments();
      } catch (err: any) {
        const detail =
          err?.response?.data?.detail ||
          'Failed to upload document. Please try again.';
        setUploadError(typeof detail === 'string' ? detail : JSON.stringify(detail));
      } finally {
        setUploading(false);
      }
    },
    [sessionId]
  );

  /**
   * Fetch the current list of documents for the session.
   */
  const refreshDocuments = useCallback(async () => {
    try {
      const result = await documentsApi.listDocuments(sessionId);
      setDocuments(
        result.documents.map((name) => ({
          name,
          uploadedAt: new Date(),
        }))
      );
    } catch {
      // Silently fail — documents list is non-critical
    }
  }, [sessionId]);

  /**
   * Delete a specific document.
   */
  const deleteDocument = useCallback(
    async (documentName: string) => {
      try {
        await documentsApi.deleteDocument(sessionId, documentName);
        setDocuments((prev) => prev.filter((d) => d.name !== documentName));
      } catch {
        setUploadError(`Failed to delete "${documentName}".`);
      }
    },
    [sessionId]
  );

  /**
   * Clear all documents for the session.
   */
  const clearAllDocuments = useCallback(async () => {
    try {
      await documentsApi.clearDocuments(sessionId);
      setDocuments([]);
    } catch {
      setUploadError('Failed to clear documents.');
    }
  }, [sessionId]);

  return {
    documents,
    uploading,
    uploadError,
    uploadSuccess,
    uploadDocument,
    refreshDocuments,
    deleteDocument,
    clearAllDocuments,
    setUploadError,
    setUploadSuccess,
  };
}
