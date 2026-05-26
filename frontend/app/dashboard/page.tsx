'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Upload, Loader2 } from 'lucide-react';
import { useDocuments } from '@/hooks/useDocuments';
import DocumentCard from '@/components/DocumentCard';
import UploadZone from '@/components/UploadZone';

export default function DashboardPage() {
  const { documents, loading, error, fetchDocuments, deleteDocument } = useDocuments();
  const [showUpload, setShowUpload] = useState(false);
  const router = useRouter();

  const handleUploadComplete = (docId: number) => {
    setShowUpload(false);
    router.push(`/analysis/${docId}`);
  };

  const handleDelete = async (id: number) => {
    if (confirm('Are you sure you want to delete this document?')) {
      await deleteDocument(id);
    }
  };

  return (
    <div className="max-w-5xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-primary">My Documents</h1>
        <button
          onClick={() => setShowUpload(!showUpload)}
          className="flex items-center gap-2 bg-accent text-primary px-4 py-2 rounded-lg font-medium hover:bg-yellow-400 transition-colors text-sm"
        >
          <Upload className="w-4 h-4" />
          Upload New
        </button>
      </div>

      {showUpload && (
        <div className="mb-8">
          <UploadZone onUploadComplete={handleUploadComplete} />
        </div>
      )}

      {loading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="w-8 h-8 animate-spin text-accent" />
        </div>
      ) : error ? (
        <div className="text-center py-12">
          <p className="text-red-500">{error}</p>
        </div>
      ) : documents.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-xl border border-gray-200">
          <Upload className="w-12 h-12 text-gray-300 mx-auto mb-4" />
          <h2 className="text-lg font-medium text-gray-600 mb-2">No documents yet</h2>
          <p className="text-gray-400 text-sm mb-4">Upload your first legal document to get started.</p>
          <button
            onClick={() => setShowUpload(true)}
            className="bg-accent text-primary px-6 py-2 rounded-lg font-medium hover:bg-yellow-400 transition-colors text-sm"
          >
            Upload Document
          </button>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {documents.map(doc => (
            <DocumentCard
              key={doc.id}
              id={doc.id}
              filename={doc.original_filename}
              uploadDate={doc.upload_date}
              riskScore={doc.risk_score}
              isAnalyzed={doc.is_analyzed}
              fileType={doc.file_type}
              onDelete={handleDelete}
            />
          ))}
        </div>
      )}
    </div>
  );
}
