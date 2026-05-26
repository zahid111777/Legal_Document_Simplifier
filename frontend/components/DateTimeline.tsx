'use client';

interface DateTimelineProps {
  data: Array<{
    event: string;
    date_or_timeframe: string;
    consequence_if_missed: string;
  }>;
}

export default function DateTimeline({ data }: DateTimelineProps) {
  if (!data.length) return <p className="text-gray-500">No dates or deadlines found.</p>;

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
          {data.map((d, i) => (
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
}
