'use client';

interface ObligationTableProps {
  data: Array<{ party: string; obligations: string[] }>;
}

export default function ObligationTable({ data }: ObligationTableProps) {
  if (!data.length) return <p className="text-gray-500">No obligations extracted.</p>;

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
          {data.map((ob, i) => (
            <tr key={i} className={i % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
              <td className="px-4 py-3 text-sm font-medium text-gray-900 align-top border-b">
                {ob.party}
              </td>
              <td className="px-4 py-3 text-sm text-gray-700 border-b">
                <ul className="list-disc list-inside space-y-1">
                  {ob.obligations.map((o, j) => (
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
}
