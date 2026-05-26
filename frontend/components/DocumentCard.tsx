'use client';

import Link from 'next/link';
import { FileText, Calendar, Trash2 } from 'lucide-react';
import RiskBadge from './RiskBadge';
import { format } from 'date-fns';

interface DocumentCardProps {
  id: number;
  filename: string;
  uploadDate: string;
  riskScore: number | null;
  isAnalyzed: boolean;
  fileType: string;
  onDelete?: (id: number) => void;
}

export default function DocumentCard({
  id, filename, uploadDate, riskScore, isAnalyzed, fileType, onDelete
}: DocumentCardProps) {
  const getRiskLevel = (score: number | null) => {
    if (score === null) return null;
    if (score <= 30) return 'LOW';
    if (score <= 60) return 'MEDIUM';
    return 'HIGH';
  };

  const getRiskColor = (score: number | null) => {
    if (score === null) return 'bg-gray-100 text-gray-600';
    if (score <= 30) return 'bg-green-100 text-green-700';
    if (score <= 60) return 'bg-yellow-100 text-yellow-700';
    return 'bg-red-100 text-red-700';
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow p-5">
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2">
          <FileText className="w-5 h-5 text-accent" />
          <h3 className="font-medium text-primary text-sm truncate max-w-[200px]">{filename}</h3>
        </div>
        {onDelete && (
          <button
            onClick={(e) => { e.preventDefault(); onDelete(id); }}
            className="text-gray-400 hover:text-red-500 transition-colors"
            title="Delete document"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        )}
      </div>

      <div className="flex items-center gap-2 text-xs text-gray-500 mb-3">
        <Calendar className="w-3 h-3" />
        <span>{format(new Date(uploadDate), 'MMM dd, yyyy')}</span>
        <span className="bg-gray-100 px-2 py-0.5 rounded text-gray-600 uppercase">
          {fileType}
        </span>
      </div>

      {isAnalyzed && riskScore !== null ? (
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className={`text-lg font-bold ${getRiskColor(riskScore)} px-2 py-0.5 rounded`}>
              {riskScore}
            </span>
            <RiskBadge severity={getRiskLevel(riskScore) || 'LOW'} />
          </div>
          <Link
            href={`/analysis/${id}`}
            className="text-sm bg-primary text-white px-3 py-1.5 rounded-lg hover:bg-gray-800 transition-colors"
          >
            View Analysis
          </Link>
        </div>
      ) : (
        <Link
          href={`/analysis/${id}`}
          className="block text-center text-sm bg-accent text-primary px-3 py-1.5 rounded-lg hover:bg-yellow-400 transition-colors font-medium"
        >
          {isAnalyzed ? 'View Results' : 'Analyze Document'}
        </Link>
      )}
    </div>
  );
}
