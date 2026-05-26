interface RiskBadgeProps {
  severity: string;
}

export default function RiskBadge({ severity }: RiskBadgeProps) {
  const upper = severity.toUpperCase();

  const colors: Record<string, string> = {
    LOW: 'bg-green-100 text-green-800 border-green-300',
    MEDIUM: 'bg-yellow-100 text-yellow-800 border-yellow-300',
    HIGH: 'bg-red-100 text-red-800 border-red-300',
  };

  return (
    <span
      className={`inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold border ${colors[upper] || colors.LOW}`}
    >
      {upper}
    </span>
  );
}
