'use client';

import { useState, useEffect, useCallback } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { Download, ArrowLeft, Loader2 } from 'lucide-react';
import api from '@/lib/api';
import RoleGuard from '@/components/RoleGuard';
import RiskGauge from '@/components/RiskGauge';
import AnalysisTabs from '@/components/AnalysisTabs';
import ChatPanel from '@/components/ChatPanel';
import ProcessingAnimation from '@/components/ProcessingAnimation';

interface AnalysisResult {
  id: number;
  document_id: number;
  pass_type: string;
  result_json: string;
  created_at: string;
}

interface DocumentInfo {
  id: number;
  original_filename: string;
  upload_date: string;
  risk_score: number | null;
  is_analyzed: boolean;
}

export default function AnalysisPage() {
  const params = useParams();
  const router = useRouter();
  const docId = Number(params.id);

  const [docInfo, setDocInfo] = useState<DocumentInfo | null>(null);
  const [results, setResults] = useState<AnalysisResult[]>([]);
  const [analyzing, setAnalyzing] = useState(false);
  const [analysisStep, setAnalysisStep] = useState(-1);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(false);

  const fetchResults = useCallback(async () => {
    try {
      const res = await api.get(`/documents/${docId}/results`);
      const data = res.data;
      setDocInfo({
        id: docId,
        original_filename: '',
        upload_date: '',
        risk_score: data.risk_score,
        is_analyzed: data.is_analyzed,
      });
      setResults(data.results);

      if (data.is_analyzed) {
        setAnalyzing(false);
        setAnalysisStep(6);
      }
      return data.is_analyzed;
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load results');
      return true; // stop polling
    } finally {
      setLoading(false);
    }
  }, [docId]);

  // Fetch document info
  useEffect(() => {
    const loadDoc = async () => {
      try {
        const res = await api.get('/documents/my');
        const doc = res.data.find((d: any) => d.id === docId);
        if (doc) {
          setDocInfo(doc);
        }
      } catch {}
    };
    loadDoc();
    fetchResults();
  }, [docId, fetchResults]);

  const startAnalysis = async () => {
    setAnalyzing(true);
    setError('');
    setAnalysisStep(0);

    // Simulate step progress
    const stepInterval = setInterval(() => {
      setAnalysisStep(prev => {
        if (prev >= 5) {
          clearInterval(stepInterval);
          return prev;
        }
        return prev + 1;
      });
    }, 8000);

    try {
      const res = await api.post(`/documents/${docId}/analyze`);
      clearInterval(stepInterval);
      setResults(res.data.results);
      setDocInfo(prev => prev ? { ...prev, risk_score: res.data.risk_score, is_analyzed: true } : null);
      setAnalysisStep(6);
      setAnalyzing(false);
    } catch (err: any) {
      clearInterval(stepInterval);
      setError(err.response?.data?.detail || 'Analysis failed. Please try again.');
      setAnalyzing(false);
    }
  };

  const downloadReport = async () => {
    setDownloading(true);
    try {
      const res = await api.get(`/documents/${docId}/report`, {
        responseType: 'blob',
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `analysis_report_${docId}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch {
      alert('Failed to download report. Please try again.');
    } finally {
      setDownloading(false);
    }
  };

  if (loading) {
    return (
      <RoleGuard>
        <div className="flex justify-center py-20">
          <Loader2 className="w-8 h-8 animate-spin text-accent" />
        </div>
      </RoleGuard>
    );
  }

  return (
    <RoleGuard>
      <div className="max-w-7xl mx-auto px-4 py-6">
        {/* Top bar */}
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between mb-6 gap-4">
          <div className="flex items-center gap-3">
            <button
              onClick={() => router.push('/dashboard')}
              className="text-gray-400 hover:text-gray-600 transition-colors"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>
            <div>
              <h1 className="text-xl font-bold text-primary">
                {docInfo?.original_filename || `Document #${docId}`}
              </h1>
              {docInfo?.upload_date && (
                <p className="text-sm text-gray-500">
                  Uploaded {new Date(docInfo.upload_date).toLocaleDateString()}
                </p>
              )}
            </div>
          </div>

          {docInfo?.is_analyzed && (
            <button
              onClick={downloadReport}
              disabled={downloading}
              className="flex items-center gap-2 bg-primary text-white px-4 py-2 rounded-lg hover:bg-gray-800 disabled:opacity-50 transition-colors text-sm"
            >
              {downloading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Download className="w-4 h-4" />}
              Download Report
            </button>
          )}
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
            {error}
          </div>
        )}

        {/* Not analyzed yet */}
        {!docInfo?.is_analyzed && !analyzing && (
          <div className="text-center py-16 bg-white rounded-xl border border-gray-200">
            <h2 className="text-lg font-medium text-gray-600 mb-2">Document Not Analyzed Yet</h2>
            <p className="text-gray-400 text-sm mb-6">
              Click below to run the AI analysis (5 passes).
            </p>
            <button
              onClick={startAnalysis}
              className="bg-accent text-primary px-8 py-3 rounded-lg font-medium hover:bg-yellow-400 transition-colors"
            >
              Start Analysis
            </button>
          </div>
        )}

        {/* Analyzing */}
        {analyzing && (
          <div className="bg-white rounded-xl border border-gray-200 p-8">
            <ProcessingAnimation currentStep={analysisStep} isComplete={false} />
          </div>
        )}

        {/* Results */}
        {docInfo?.is_analyzed && results.length > 0 && (
          <div className="flex flex-col lg:flex-row gap-6">
            {/* Left - Main content */}
            <div className="flex-1 min-w-0">
              {/* Risk Gauge */}
              <div className="mb-6">
                <RiskGauge score={docInfo.risk_score || 0} />
              </div>

              {/* Tabs */}
              <div className="bg-white rounded-xl border border-gray-200 p-6">
                <AnalysisTabs results={results} />
              </div>
            </div>

            {/* Right - Chat Panel */}
            <div className="w-full lg:w-96 flex-shrink-0">
              <div className="sticky top-20">
                <ChatPanel documentId={docId} />
              </div>
            </div>
          </div>
        )}
      </div>
    </RoleGuard>
  );
}
