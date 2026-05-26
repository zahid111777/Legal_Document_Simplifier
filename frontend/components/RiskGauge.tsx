'use client';

interface RiskGaugeProps {
  score: number;
}

export default function RiskGauge({ score }: RiskGaugeProps) {
  const getColor = () => {
    if (score <= 30) return '#22C55E';
    if (score <= 60) return '#EAB308';
    return '#EF4444';
  };

  const getLabel = () => {
    if (score <= 30) return 'Low Risk';
    if (score <= 60) return 'Medium Risk';
    return 'High Risk';
  };

  const getBgColor = () => {
    if (score <= 30) return 'bg-green-50 border-green-200';
    if (score <= 60) return 'bg-yellow-50 border-yellow-200';
    return 'bg-red-50 border-red-200';
  };

  // SVG semicircle gauge
  const radius = 80;
  const circumference = Math.PI * radius;
  const progress = (score / 100) * circumference;

  return (
    <div className={`flex flex-col items-center p-6 rounded-xl border ${getBgColor()}`}>
      <svg width="200" height="120" viewBox="0 0 200 120">
        {/* Background arc */}
        <path
          d="M 20 100 A 80 80 0 0 1 180 100"
          fill="none"
          stroke="#e5e7eb"
          strokeWidth="12"
          strokeLinecap="round"
        />
        {/* Progress arc */}
        <path
          d="M 20 100 A 80 80 0 0 1 180 100"
          fill="none"
          stroke={getColor()}
          strokeWidth="12"
          strokeLinecap="round"
          strokeDasharray={`${progress} ${circumference}`}
          className="transition-all duration-1000 ease-out"
        />
        {/* Score text */}
        <text
          x="100"
          y="85"
          textAnchor="middle"
          className="text-3xl font-bold"
          fill={getColor()}
          fontSize="36"
          fontWeight="bold"
        >
          {score}
        </text>
        <text
          x="100"
          y="108"
          textAnchor="middle"
          fill="#6b7280"
          fontSize="12"
        >
          out of 100
        </text>
      </svg>
      <span
        className="text-lg font-semibold mt-1"
        style={{ color: getColor() }}
      >
        {getLabel()}
      </span>
    </div>
  );
}
