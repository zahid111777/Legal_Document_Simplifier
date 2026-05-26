'use client';

interface QuestionListProps {
  questions: string[];
}

export default function QuestionList({ questions }: QuestionListProps) {
  if (!questions.length) return <p className="text-gray-500">No questions generated.</p>;

  return (
    <div className="space-y-3">
      {questions.map((q, i) => (
        <div key={i} className="p-4 bg-white rounded-lg border border-gray-200 flex items-start gap-3">
          <span className="bg-accent text-primary w-7 h-7 rounded-full flex items-center justify-center text-sm font-bold flex-shrink-0">
            {i + 1}
          </span>
          <p className="text-gray-700">{q}</p>
        </div>
      ))}
    </div>
  );
}
