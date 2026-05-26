'use client';

import { useState } from 'react';
import RiskBadge from './RiskBadge';

interface AnalysisResult {
  pass_type: string;
  result_json: string;
}

interface AnalysisTabsProps {
  results: AnalysisResult[];
}

const TABS = [
  { key: 'summary', label: 'Summary' },
  { key: 'risks', label: 'Risky Clauses' },
  { key: 'obligations', label: 'Obligations' },
  { key: 'dates', label: 'Key Dates' },
  { key: 'questions', label: 'Questions' },
];

export default function AnalysisTabs({ results }: AnalysisTabsProps) {
  const [activeTab, setActiveTab] = useState('summary');

  const getResult = (passType: string): string => {
    const r = results.find(r => r.pass_type === passType);
    return r?.result_json || '';
  };

  const renderSummary = () => {
    const text = getResult('summary');
    if (!text) return <p className="text-gray-500">No summary available.</p>;
    return (
      <div className="prose max-w-none">
        {text.split('\n').map((line, i) => {
          const trimmed = line.trim();
          if (!trimmed) return null;
          // Clean markdown bullets
          let display = trimmed;
          if (display.startsWith('- ') || display.startsWith('* ')) {
            display = display.substring(2);
          }
          if (display.startsWith('• ')) {
            display = display.substring(2);
          }
          return (
            <div key={i} className="flex items-start gap-2 mb-3">
              <span className="text-accent mt-1">•</span>
              <p className="text-gray-700">{display}</p>
            </div>
          );
        })}
      </div>
    );
  };

  const renderRisks = () => {
    const raw = getResult('risks');
    if (!raw) return <p className="text-gray-500">No risk analysis available.</p>;
    try {
      const risks = JSON.parse(raw);
      if (!risks.length) {
        return (
          <div className="text-center py-8">
            <p className="text-green-600 text-lg font-medium">No risky clauses detected ✅</p>
          </div>
        );
      }
      return (
        <div className="space-y-4">
          {risks.map((clause: any, i: number) => {
            const severity = (clause.severity || 'LOW').toUpperCase();
            const bgColor = severity === 'HIGH' ? 'bg-red-50 border-red-200'
              : severity === 'MEDIUM' ? 'bg-yellow-50 border-yellow-200'
              : 'bg-green-50 border-green-200';
            return (
              <div key={i} className={`p-4 rounded-lg border ${bgColor}`}>
                <div className="flex items-center gap-2 mb-2">
                  <RiskBadge severity={severity} />
                  <span className="text-sm text-gray-500">Clause {i + 1}</span>
                </div>
                <blockquote className="border-l-4 border-gray-300 pl-3 mb-2 text-gray-600 italic text-sm">
                  &ldquo;{clause.clause}&rdquo;
                </blockquote>
                <p className="text-gray-700 text-sm">{clause.explanation}</p>
              </div>
            );
          })}
        </div>
      );
    } catch {
      return <p className="text-gray-500">Could not parse risk analysis.</p>;
    }
  };

  const renderObligations = () => {
    const raw = getResult('obligations');
    if (!raw) return <p className="text-gray-500">No obligations data available.</p>;
    try {
      const obligations = JSON.parse(raw);
      if (!obligations.length) return <p className="text-gray-500">No obligations extracted.</p>;
      return (
        <div className="overflow-x-auto">
          <table className="w-full border-collapse">
            <thead>
              <tr className="bg-primary text-white">
                <th className="px-4 py-3 text-left text-sm font-medium w-1/4">Party</th>
                <th className="px-4 py-3 text-left text-sm font-medium">Obligations</th>
              </tr>
            </thead>
            <tbody>
              {obligations.map((ob: any, i: number) => (
                <tr key={i} className={i % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                  <td className="px-4 py-3 text-sm font-medium text-gray-900 align-top border-b">
                    {ob.party}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-700 border-b">
                    <ul className="list-disc list-inside space-y-1">
                      {(ob.obligations || []).map((o: string, j: number) => (
                        <li key={j}>{o}</li>
                      ))}
                    </ul>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    } catch {
      return <p className="text-gray-500">Could not parse obligations.</p>;
    }
  };

  const renderDates = () => {
    const raw = getResult('dates');
    if (!raw) return <p className="text-gray-500">No dates data available.</p>;
    try {
      const dates = JSON.parse(raw);
      if (!dates.length) return <p className="text-gray-500">No dates or deadlines found.</p>;
      return (
        <div className="overflow-x-auto">
          <table className="w-full border-collapse">
            <thead>
              <tr className="bg-primary text-white">
                <th className="px-4 py-3 text-left text-sm font-medium">Event</th>
                <th className="px-4 py-3 text-left text-sm font-medium">Date/Timeframe</th>
                <th className="px-4 py-3 text-left text-sm font-medium">Consequence if Missed</th>
              </tr>
            </thead>
            <tbody>
              {dates.map((d: any, i: number) => (
                <tr key={i} className={i % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                  <td className="px-4 py-3 text-sm text-gray-900 border-b">{d.event}</td>
                  <td className="px-4 py-3 text-sm text-gray-700 border-b">{d.date_or_timeframe}</td>
                  <td className="px-4 py-3 text-sm border-b">
                    {d.consequence_if_missed === 'Not specified' ? (
                      <span className="text-gray-400 italic">Not specified</span>
                    ) : (
                      <span className="text-gray-700">{d.consequence_if_missed}</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    } catch {
      return <p className="text-gray-500">Could not parse dates.</p>;
    }
  };

  const renderQuestions = () => {
    const raw = getResult('questions');
    if (!raw) return <p className="text-gray-500">No questions available.</p>;
    try {
      const questions = JSON.parse(raw);
      if (!questions.length) return <p className="text-gray-500">No questions generated.</p>;
      return (
        <div className="space-y-3">
          {questions.map((q: string, i: number) => (
            <div key={i} className="p-4 bg-white rounded-lg border border-gray-200 flex items-start gap-3">
              <span className="bg-accent text-primary w-7 h-7 rounded-full flex items-center justify-center text-sm font-bold flex-shrink-0">
                {i + 1}
              </span>
              <p className="text-gray-700">{q}</p>
            </div>
          ))}
        </div>
      );
    } catch {
      return <p className="text-gray-500">Could not parse questions.</p>;
    }
  };

  const renderContent = () => {
    switch (activeTab) {
      case 'summary': return renderSummary();
      case 'risks': return renderRisks();
      case 'obligations': return renderObligations();
      case 'dates': return renderDates();
      case 'questions': return renderQuestions();
      default: return null;
    }
  };

  return (
    <div>
      <div className="flex border-b border-gray-200 mb-6 overflow-x-auto">
        {TABS.map(tab => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`px-4 py-2.5 text-sm font-medium whitespace-nowrap border-b-2 transition-colors ${
              activeTab === tab.key
                ? 'border-accent text-primary'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>
      <div>{renderContent()}</div>
    </div>
  );
}
