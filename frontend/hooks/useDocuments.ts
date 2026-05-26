'use client';

import { useState, useEffect, useCallback } from 'react';
import api from '@/lib/api';

interface Document {
  id: number;
  original_filename: string;
  file_type: string;
  risk_score: number | null;
  upload_date: string;
  is_analyzed: boolean;
}

export function useDocuments() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDocuments = useCallback(async () => {
    try {
      setLoading(true);
      const res = await api.get('/documents/my');
      setDocuments(res.data);
      setError(null);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch documents');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  const deleteDocument = async (id: number) => {
    await api.delete(`/documents/${id}`);
    setDocuments(prev => prev.filter(d => d.id !== id));
  };

  return { documents, loading, error, fetchDocuments, deleteDocument };
}
