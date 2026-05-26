'use client';

import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, Image, File, Loader2 } from 'lucide-react';
import api from '@/lib/api';
import { useAuth } from '@/lib/auth';
import { useRouter } from 'next/navigation';

interface UploadZoneProps {
  onUploadComplete?: (docId: number) => void;
}

const ACCEPTED_TYPES: Record<string, string[]> = {
  'application/pdf': ['.pdf'],
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
  'text/plain': ['.txt'],
  'image/png': ['.png'],
  'image/jpeg': ['.jpg', '.jpeg'],
};

export default function UploadZone({ onUploadComplete }: UploadZoneProps) {
  const { user } = useAuth();
  const router = useRouter();
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback(
    async (acceptedFiles: globalThis.File[]) => {
      if (!user) {
        router.push('/login');
        return;
      }

      const file = acceptedFiles[0];
      if (!file) return;

      if (file.size > 10 * 1024 * 1024) {
        setError('File size exceeds 10MB limit.');
        return;
      }

      setUploading(true);
      setError(null);

      const formData = new FormData();
      formData.append('file', file);

      try {
        const res = await api.post('/documents/upload', formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
        });
        if (onUploadComplete) {
          onUploadComplete(res.data.id);
        } else {
          router.push(`/analysis/${res.data.id}`);
        }
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Upload failed. Please try again.');
      } finally {
        setUploading(false);
      }
    },
    [user, router, onUploadComplete]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    maxFiles: 1,
    disabled: uploading,
  });

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all duration-200
          ${isDragActive ? 'border-accent bg-amber-50 scale-[1.02]' : 'border-gray-300 bg-white hover:border-accent hover:bg-gray-50'}
          ${uploading ? 'opacity-60 pointer-events-none' : ''}
        `}
      >
        <input {...getInputProps()} />

        {uploading ? (
          <div className="flex flex-col items-center gap-3">
            <Loader2 className="w-12 h-12 text-accent animate-spin" />
            <p className="text-lg font-medium text-gray-700">Uploading & extracting text...</p>
          </div>
        ) : (
          <>
            <Upload className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <p className="text-lg font-medium text-gray-700 mb-2">
              {isDragActive ? 'Drop your document here' : 'Drag & drop your legal document'}
            </p>
            <p className="text-sm text-gray-500 mb-4">or click to browse files</p>
            <div className="flex justify-center gap-4 text-xs text-gray-400">
              <span className="flex items-center gap-1"><FileText className="w-4 h-4" /> PDF</span>
              <span className="flex items-center gap-1"><File className="w-4 h-4" /> DOCX</span>
              <span className="flex items-center gap-1"><File className="w-4 h-4" /> TXT</span>
              <span className="flex items-center gap-1"><Image className="w-4 h-4" /> Image</span>
            </div>
            <p className="text-xs text-gray-400 mt-2">Up to 10MB</p>
          </>
        )}
      </div>

      {error && (
        <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm text-center">
          {error}
        </div>
      )}
    </div>
  );
}
