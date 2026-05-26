'use client';

import { CheckCircle, Loader2, Circle } from 'lucide-react';

interface ProcessingAnimationProps {
  currentStep: number; // 0-5, -1 = not started
  isComplete: boolean;
}

const STEPS = [
  'Text extracted',
  'Analyzing summary...',
  'Detecting risky clauses...',
  'Extracting obligations...',
  'Finding key dates...',
  'Generating questions...',
];

export default function ProcessingAnimation({ currentStep, isComplete }: ProcessingAnimationProps) {
  return (
    <div className="max-w-md mx-auto py-12">
      <div className="text-center mb-8">
        <div className="w-16 h-16 mx-auto mb-4 relative">
          {!isComplete && (
            <Loader2 className="w-16 h-16 text-accent animate-spin" />
          )}
          {isComplete && (
            <CheckCircle className="w-16 h-16 text-green-500" />
          )}
        </div>
        <h2 className="text-xl font-semibold text-primary">
          {isComplete ? 'Analysis Complete!' : 'Analyzing Your Document'}
        </h2>
        <p className="text-gray-500 text-sm mt-1">
          {isComplete ? 'Your results are ready.' : 'This may take a minute...'}
        </p>
      </div>

      <div className="space-y-3">
        {STEPS.map((step, i) => {
          const isDone = i < currentStep || isComplete;
          const isCurrent = i === currentStep && !isComplete;

          return (
            <div key={i} className="flex items-center gap-3">
              {isDone ? (
                <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />
              ) : isCurrent ? (
                <Loader2 className="w-5 h-5 text-accent animate-spin flex-shrink-0" />
              ) : (
                <Circle className="w-5 h-5 text-gray-300 flex-shrink-0" />
              )}
              <span className={`text-sm ${isDone ? 'text-green-700' : isCurrent ? 'text-primary font-medium' : 'text-gray-400'}`}>
                {step}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
