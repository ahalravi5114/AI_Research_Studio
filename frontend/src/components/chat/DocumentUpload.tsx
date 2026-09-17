// DocumentUpload.tsx — Phase 3 RAG document upload panel component

import { useCallback, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useDocuments } from '../../hooks/useDocuments';

interface DocumentUploadProps {
  sessionId: string;
}

const ALLOWED_TYPES = ['.pdf', '.txt', '.docx', '.md'];
const MAX_SIZE_MB = 20;

export function DocumentUpload({ sessionId }: DocumentUploadProps) {
  const {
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
  } = useDocuments(sessionId);

  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    refreshDocuments();
  }, [refreshDocuments]);

  // Auto-clear status messages after 4 seconds
  useEffect(() => {
    if (uploadSuccess) {
      const timer = setTimeout(() => setUploadSuccess(null), 4000);
      return () => clearTimeout(timer);
    }
  }, [uploadSuccess, setUploadSuccess]);

  useEffect(() => {
    if (uploadError) {
      const timer = setTimeout(() => setUploadError(null), 5000);
      return () => clearTimeout(timer);
    }
  }, [uploadError, setUploadError]);

  const handleFileChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (!file) return;

      const ext = '.' + file.name.split('.').pop()?.toLowerCase();
      if (!ALLOWED_TYPES.includes(ext)) {
        setUploadError(`File type "${ext}" is not supported. Use: ${ALLOWED_TYPES.join(', ')}`);
        return;
      }
      if (file.size > MAX_SIZE_MB * 1024 * 1024) {
        setUploadError(`File is too large. Maximum size is ${MAX_SIZE_MB} MB.`);
        return;
      }

      uploadDocument(file);
      // Reset the input so same file can be re-uploaded if needed
      if (fileInputRef.current) fileInputRef.current.value = '';
    },
    [uploadDocument, setUploadError]
  );

  const handleDrop = useCallback(
    (e: React.DragEvent<HTMLDivElement>) => {
      e.preventDefault();
      const file = e.dataTransfer.files?.[0];
      if (file) {
        const syntheticEvent = {
          target: { files: e.dataTransfer.files },
        } as unknown as React.ChangeEvent<HTMLInputElement>;
        handleFileChange(syntheticEvent);
      }
    },
    [handleFileChange]
  );

  const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
  };

  const formatFileSize = (name: string) => name;

  return (
    <div className="flex flex-col gap-4">
      {/* Header */}
      <div className="flex items-center gap-2">
        <svg className="w-4 h-4 text-accent" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        <span className="text-sm font-semibold text-text-primary">Research Documents</span>
      </div>

      <p className="text-xs text-text-muted leading-relaxed">
        Upload documents (PDF, TXT, DOCX) to let the AI answer questions based on their content.
      </p>

      {/* Drop Zone */}
      <div
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        className="relative border-2 border-dashed border-border rounded-xl p-4 text-center cursor-pointer hover:border-accent/60 hover:bg-accent/5 transition-all duration-200"
        onClick={() => fileInputRef.current?.click()}
      >
        {uploading ? (
          <div className="flex flex-col items-center gap-2 py-2">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
              className="w-6 h-6 border-2 border-accent border-t-transparent rounded-full"
            />
            <span className="text-xs text-text-muted">Processing document...</span>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2 py-2">
            <svg className="w-8 h-8 text-text-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
            <span className="text-xs text-text-muted">
              <span className="text-accent font-medium">Click to upload</span> or drag & drop
            </span>
            <span className="text-xs text-text-muted opacity-60">
              PDF, TXT, DOCX — max {MAX_SIZE_MB} MB
            </span>
          </div>
        )}
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.txt,.docx,.md"
          className="hidden"
          onChange={handleFileChange}
          disabled={uploading}
          id="rag-file-input"
        />
      </div>

      {/* Status Messages */}
      <AnimatePresence>
        {uploadSuccess && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            className="flex items-start gap-2 p-3 rounded-lg bg-green-500/10 border border-green-500/20 text-green-400 text-xs"
          >
            <svg className="w-4 h-4 shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd"
                d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                clipRule="evenodd" />
            </svg>
            <span>{uploadSuccess}</span>
          </motion.div>
        )}

        {uploadError && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            className="flex items-start gap-2 p-3 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-xs"
          >
            <svg className="w-4 h-4 shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd"
                d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z"
                clipRule="evenodd" />
            </svg>
            <span>{uploadError}</span>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Uploaded Documents List */}
      {documents.length > 0 && (
        <div className="flex flex-col gap-2">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-text-muted uppercase tracking-wider">
              {documents.length} Document{documents.length !== 1 ? 's' : ''} Indexed
            </span>
            <button
              onClick={() => clearAllDocuments()}
              className="text-xs text-red-400/70 hover:text-red-400 transition-colors"
            >
              Clear all
            </button>
          </div>

          <div className="flex flex-col gap-1 max-h-48 overflow-y-auto pr-1">
            <AnimatePresence>
              {documents.map((doc) => (
                <motion.div
                  key={doc.name}
                  initial={{ opacity: 0, x: -8 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -8 }}
                  className="flex items-center gap-2 p-2 rounded-lg bg-surface/60 border border-border/50 group"
                >
                  {/* File type icon */}
                  <div className="w-6 h-6 rounded flex items-center justify-center bg-accent/10 shrink-0">
                    <svg className="w-3 h-3 text-accent" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd"
                        d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4z"
                        clipRule="evenodd" />
                    </svg>
                  </div>

                  {/* Document name */}
                  <span
                    className="flex-1 text-xs text-text-primary truncate"
                    title={doc.name}
                  >
                    {formatFileSize(doc.name)}
                  </span>

                  {/* Delete button */}
                  <button
                    onClick={() => deleteDocument(doc.name)}
                    className="opacity-0 group-hover:opacity-100 text-text-muted hover:text-red-400 transition-all"
                    title="Remove document"
                  >
                    <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>

          <p className="text-xs text-text-muted/70 leading-relaxed mt-1">
            💡 Now ask a question — the AI will answer using your documents.
          </p>
        </div>
      )}
    </div>
  );
}
