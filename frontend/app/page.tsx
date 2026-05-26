'use client';

import { Shield, FileSearch, MessageCircle, FileText } from 'lucide-react';
import UploadZone from '@/components/UploadZone';

export default function Home() {
  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="py-20 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <h1 className="text-4xl md:text-5xl font-bold text-primary mb-4 leading-tight">
            Understand Any Legal Document
            <br />
            <span className="text-accent">in 60 Seconds</span>
          </h1>
          <p className="text-gray-600 text-lg mb-10 max-w-2xl mx-auto">
            Upload your contract, lease, NDA, or any legal document.
            Get a plain-language summary, risk detection, and smart questions to ask before signing.
          </p>
          <UploadZone />
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16 px-4 bg-white">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-2xl font-bold text-primary text-center mb-12">What You Get</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center p-6 rounded-xl border border-gray-100 hover:shadow-md transition-shadow">
              <div className="w-12 h-12 bg-amber-50 rounded-lg flex items-center justify-center mx-auto mb-4">
                <FileSearch className="w-6 h-6 text-accent" />
              </div>
              <h3 className="font-semibold text-primary mb-2">Plain Language Summary</h3>
              <p className="text-gray-500 text-sm">
                Complex legal jargon translated into simple bullet points anyone can understand.
              </p>
            </div>
            <div className="text-center p-6 rounded-xl border border-gray-100 hover:shadow-md transition-shadow">
              <div className="w-12 h-12 bg-red-50 rounded-lg flex items-center justify-center mx-auto mb-4">
                <Shield className="w-6 h-6 text-red-500" />
              </div>
              <h3 className="font-semibold text-primary mb-2">Risk Detection</h3>
              <p className="text-gray-500 text-sm">
                AI identifies unfair clauses, hidden fees, and risky terms with severity ratings.
              </p>
            </div>
            <div className="text-center p-6 rounded-xl border border-gray-100 hover:shadow-md transition-shadow">
              <div className="w-12 h-12 bg-blue-50 rounded-lg flex items-center justify-center mx-auto mb-4">
                <MessageCircle className="w-6 h-6 text-blue-500" />
              </div>
              <h3 className="font-semibold text-primary mb-2">Chat with Document</h3>
              <p className="text-gray-500 text-sm">
                Ask questions about your document and get instant, accurate answers from AI.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-4 text-center border-t border-gray-200">
        <p className="text-gray-400 text-sm">
          ⚖️ This tool is not a substitute for professional legal advice.
        </p>
      </footer>
    </div>
  );
}
