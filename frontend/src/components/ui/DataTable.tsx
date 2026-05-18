import { useReactTable, getCoreRowModel, getSortedRowModel, getFilteredRowModel,
  flexRender, SortingState, ColumnDef } from "@tanstack/react-table";
import { useMemo, useState } from "react";
import { ArrowDown, ArrowUp, ChevronsUpDown } from "lucide-react";
import { cn } from "@/lib/utils";

interface DataTableProps<T> {
  columns: ColumnDef<T, any>[];
  data: T[];
  globalFilter?: string;
  onRowClick?: (row: T) => void;
  empty?: string;
  compact?: boolean;
  virtualRows?: boolean;
  virtualHeight?: number;
  rowHeight?: number;
  virtualThreshold?: number;
}

export function DataTable<T>({
  columns,
  data,
  globalFilter,
  onRowClick,
  empty = "Sem dados.",
  compact,
  virtualRows = false,
  virtualHeight = 520,
  rowHeight,
  virtualThreshold = 120,
}: DataTableProps<T>) {
  const [sorting, setSorting] = useState<SortingState>([]);
  const [scrollTop, setScrollTop] = useState(0);
  const table = useReactTable({
    data, columns, state: { sorting, globalFilter },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getFilteredRowModel: getFilteredRowModel(),
  });

  const rows = table.getRowModel().rows;
  const estimatedRowHeight = rowHeight ?? (compact ? 36 : 42);
  const useVirtual = virtualRows && rows.length >= virtualThreshold;
  const overscan = 10;

  const virtual = useMemo(() => {
    if (!useVirtual) {
      return {
        start: 0,
        end: rows.length,
        top: 0,
        bottom: 0,
      };
    }
    const start = Math.max(0, Math.floor(scrollTop / estimatedRowHeight) - overscan);
    const visibleCount = Math.ceil(virtualHeight / estimatedRowHeight) + (overscan * 2);
    const end = Math.min(rows.length, start + visibleCount);
    return {
      start,
      end,
      top: start * estimatedRowHeight,
      bottom: Math.max(0, (rows.length - end) * estimatedRowHeight),
    };
  }, [useVirtual, rows.length, scrollTop, estimatedRowHeight, virtualHeight]);

  const visibleRows = useVirtual ? rows.slice(virtual.start, virtual.end) : rows;

  return (
    <div
      className="overflow-auto border border-slate-200 rounded-lg bg-white"
      style={useVirtual ? { maxHeight: virtualHeight } : undefined}
      onScroll={useVirtual ? (e) => setScrollTop(e.currentTarget.scrollTop) : undefined}
    >
      <table className="min-w-full text-sm">
        <thead className="bg-slate-50 border-b border-slate-200 sticky top-0">
          {table.getHeaderGroups().map((hg) => (
            <tr key={hg.id}>
              {hg.headers.map((h) => (
                <th key={h.id}
                    className={cn("text-left font-medium text-slate-600 px-3 py-2 whitespace-nowrap",
                      h.column.getCanSort() && "cursor-pointer select-none hover:bg-slate-100")}
                    onClick={h.column.getToggleSortingHandler()}>
                  <div className="inline-flex items-center gap-1">
                    {flexRender(h.column.columnDef.header, h.getContext())}
                    {h.column.getCanSort() && (
                      h.column.getIsSorted() === "asc" ? <ArrowUp className="h-3 w-3" /> :
                      h.column.getIsSorted() === "desc" ? <ArrowDown className="h-3 w-3" /> :
                      <ChevronsUpDown className="h-3 w-3 opacity-30" />
                    )}
                  </div>
                </th>
              ))}
            </tr>
          ))}
        </thead>
        <tbody className="divide-y divide-slate-100">
          {rows.length === 0 && (
            <tr><td colSpan={columns.length} className="text-center py-8 text-slate-400">{empty}</td></tr>
          )}
          {useVirtual && virtual.top > 0 && (
            <tr>
              <td colSpan={columns.length} style={{ height: virtual.top, padding: 0, border: 0 }} />
            </tr>
          )}
          {visibleRows.map((row) => (
            <tr key={row.id}
                className={cn(onRowClick && "cursor-pointer hover:bg-brand-50/50", compact ? "text-xs" : "")}
                onClick={() => onRowClick?.(row.original)}>
              {row.getVisibleCells().map((cell) => (
                <td key={cell.id} className={cn("px-3 whitespace-nowrap", compact ? "py-1.5" : "py-2")}>
                  {flexRender(cell.column.columnDef.cell, cell.getContext())}
                </td>
              ))}
            </tr>
          ))}
          {useVirtual && virtual.bottom > 0 && (
            <tr>
              <td colSpan={columns.length} style={{ height: virtual.bottom, padding: 0, border: 0 }} />
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

export function exportCSV(rows: any[], filename: string) {
  if (!rows.length) return;
  const cols = Object.keys(rows[0]);
  const esc = (v: any) => {
    if (v == null) return "";
    const s = String(v).replace(/"/g, '""');
    return /[",\n;]/.test(s) ? `"${s}"` : s;
  };
  const csv = [cols.join(";"), ...rows.map((r) => cols.map((c) => esc(r[c])).join(";"))].join("\n");
  const blob = new Blob(["\ufeff" + csv], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url; a.download = filename; a.click();
  URL.revokeObjectURL(url);
}
