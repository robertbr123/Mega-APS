import { Button } from "./Button";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { fmtInt } from "@/lib/utils";

export function Paginacao({
  page, totalPages, total, pageSize, onPage,
}: {
  page: number; totalPages: number; total: number; pageSize: number;
  onPage: (p: number) => void;
}) {
  if (!totalPages || totalPages <= 1) return null;
  const ini = (page - 1) * pageSize + 1;
  const fim = Math.min(page * pageSize, total);
  return (
    <div className="flex items-center justify-between p-3 border-t border-slate-100">
      <div className="text-xs text-slate-500">
        Mostrando <b>{fmtInt(ini)}–{fmtInt(fim)}</b> de <b>{fmtInt(total)}</b>
      </div>
      <div className="flex items-center gap-1">
        <Button size="sm" variant="secondary" disabled={page === 1} onClick={() => onPage(1)}>««</Button>
        <Button size="sm" variant="secondary" disabled={page === 1} onClick={() => onPage(page - 1)}>
          <ChevronLeft className="h-3 w-3" />
        </Button>
        <span className="text-sm tabular-nums px-2">{page} / {totalPages}</span>
        <Button size="sm" variant="secondary" disabled={page >= totalPages} onClick={() => onPage(page + 1)}>
          <ChevronRight className="h-3 w-3" />
        </Button>
        <Button size="sm" variant="secondary" disabled={page >= totalPages} onClick={() => onPage(totalPages)}>»»</Button>
      </div>
    </div>
  );
}
