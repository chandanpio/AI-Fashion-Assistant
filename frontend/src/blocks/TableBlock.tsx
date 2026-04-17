import { useState, useMemo } from "react";

type Props = {
  headers: string[];
  rows: string[][];
  sortable?: boolean;
  filterable?: boolean;
  caption?: string;
};

export function TableBlock({ headers, rows, sortable = true, filterable = true, caption }: Props) {
  const [sortCol, setSortCol] = useState<number | null>(null);
  const [sortDesc, setSortDesc] = useState(false);
  const [filterText, setFilterText] = useState("");

  // Enhanced error checking
  if (!headers || headers.length === 0) {
    console.error(`❌ TableBlock ERROR: headers is missing or empty!`, { headers, rows });
    return (
      <div className="p-6 bg-red-50 border-2 border-red-200 rounded-lg my-4">
        <p className="text-red-700 font-semibold text-lg">⚠️ Table Error</p>
        <p className="text-red-600 text-sm mt-2">Table headers are missing. Cannot render table.</p>
      </div>
    );
  }

  if (!rows || rows.length === 0) {
    console.warn(`⚠️ TableBlock WARNING: rows is empty!`, { headers, rows });
    return (
      <div className="p-6 bg-blue-50 border-2 border-blue-200 rounded-lg my-4">
        <p className="text-blue-700 font-semibold text-lg">ℹ️ Empty Table</p>
        <p className="text-blue-600 text-sm mt-2">Table has {headers.length} column(s) but no data rows.</p>
        <div className="mt-3 text-xs text-blue-500">
          <strong>Columns:</strong> {headers.join(", ")}
        </div>
      </div>
    );
  }

  // Validate row consistency
  const rowsWithValidation = rows.map((row, idx) => {
    if (!Array.isArray(row) || row.length !== headers.length) {
      console.warn(
        `⚠️ TableBlock WARNING: row ${idx} has ${row?.length || 0} cells, expected ${headers.length}`,
        { row, headers }
      );
      // Pad or truncate row
      return [...row.slice(0, headers.length), ...Array(Math.max(0, headers.length - row.length)).fill("")];
    }
    return row;
  });
  
  // Detect if a column contains numeric values (now rowsWithValidation is available)
  const isNumericColumn = (colIdx: number): boolean => {
    if (rowsWithValidation.length === 0) return false;
    return rowsWithValidation.slice(0, 5).every(
      (row) => row[colIdx] === '' || !isNaN(parseFloat(row[colIdx]))
    );
  };

  console.log(`📋 TableBlock rendering with ${headers.length} columns, ${rowsWithValidation.length} rows:`, {
    headers,
    rowCount: rowsWithValidation.length,
    firstRow: rowsWithValidation[0]
  });

  const filteredRows = useMemo(() => {
    if (!filterText) return rowsWithValidation;
    return rowsWithValidation.filter((row) =>
      row.some((cell) => cell && cell.toString().toLowerCase().includes(filterText.toLowerCase()))
    );
  }, [rowsWithValidation, filterText]);

  const sortedRows = useMemo(() => {
    if (sortCol === null) return filteredRows;
    
    return [...filteredRows].sort((a, b) => {
      const aVal = a[sortCol] || "";
      const bVal = b[sortCol] || "";
      
      // Numeric sort if column is numeric
      if (isNumericColumn(sortCol) && aVal && bVal) {
        const anum = parseFloat(aVal);
        const bnum = parseFloat(bVal);
        if (!isNaN(anum) && !isNaN(bnum)) {
          return sortDesc ? bnum - anum : anum - bnum;
        }
      }
      
      // Fallback to text sort
      const cmp = (aVal || "").localeCompare(bVal || "", undefined, { numeric: true });
      return sortDesc ? -cmp : cmp;
    });
  }, [filteredRows, sortCol, sortDesc]);

  return (
    <div className="flex flex-col gap-3 my-4">
      {filterable && (
        <input
          type="text"
          placeholder="🔍 Search table..."
          value={filterText}
          onChange={(e) => setFilterText(e.target.value)}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg text-gray-900 placeholder-gray-500 bg-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        />
      )}
      
      <div className="overflow-x-auto rounded-lg border border-gray-200 shadow-sm">
        <table className="w-full border-collapse bg-white" role="table" aria-label={caption || "Data table"} aria-describedby={sortable ? "table-sort-info" : undefined}>
          <thead>
            <tr className="bg-gradient-to-r from-blue-50 to-indigo-50 border-b-2 border-blue-200 sticky top-0 z-10">
              {headers.map((header, idx) => (
                <th
                  key={header}
                  onClick={() => {
                    if (sortable) {
                      if (sortCol === idx) {
                        setSortDesc(!sortDesc);
                      } else {
                        setSortCol(idx);
                        setSortDesc(false);
                      }
                    }
                  }}
                  className={`px-4 py-3 text-left text-sm font-semibold text-gray-700 border-r border-blue-200 last:border-r-0 ${
                    sortable ? "cursor-pointer hover:bg-blue-100 transition-colors" : ""
                  }`}
                  scope="col"
                  aria-sort={sortable && sortCol === idx ? (sortDesc ? 'descending' : 'ascending') : 'none'}
                  role="columnheader"
                >
                  <div className="flex items-center gap-2">
                    {header}
                    {sortable && sortCol === idx && (
                      <span className="text-blue-600 text-base" aria-hidden="true">{sortDesc ? "↓" : "↑"}</span>
                    )}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {sortedRows.map((row, rowIdx) => (
              <tr
                key={row.join('|') + rowIdx}
                className={`transition-colors ${
                  rowIdx % 2 === 0 
                    ? "bg-white hover:bg-gray-50" 
                    : "bg-gray-50/50 hover:bg-gray-100"
                }`}
                role="row"
              >
                {row.map((cell, cellIdx) => (
                  <td
                    key={cellIdx}
                    className="px-4 py-3 text-sm text-gray-800 border-r border-gray-100 last:border-r-0 break-words"
                    role="gridcell"
                  >
                    {cell || '—'}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      
      {filteredRows.length === 0 && (
        <div className="text-center py-8 text-gray-500">
          No results found for "{filterText}"
        </div>
      )}
      
      <div className="text-xs text-gray-500 text-right mt-2">
        {sortable && <span id="table-sort-info">Click column headers to sort • </span>}
        Showing {sortedRows.length} of {rows.length} rows
      </div>
    </div>
  );
}
