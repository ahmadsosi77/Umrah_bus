import { Value } from "@/components/Shared/Value/Value";
import { Link } from "react-router-dom";
import {
  getCoreRowModel,
  useReactTable,
  flexRender,
} from "@tanstack/react-table";
import { type Row } from "@/types/models";
import { useText } from "@/hooks/useText";
import { useLabel } from "@/locales/labels";
import { cols, flatten } from "@/utils/records";
import "./Table.css";
export default function Table({ kind, rows }: { kind: string; rows: Row[] }) {
  const t = useText(),
    l = useLabel();
  const table = useReactTable<Row>({
    data: rows.map(flatten),
    getCoreRowModel: getCoreRowModel(),
    manualPagination: true,
    columns: cols[kind].split(" ").map((k) => ({
      accessorKey: k,
      header: l(k),
      cell: ({ getValue }) => <Value field={k} value={getValue()} />,
    })),
  });
  return rows.length ? (
    <div className="data-table" tabIndex={0}>
      <table>
        <thead>
          <tr>
            {table.getFlatHeaders().map((h) => (
              <th key={h.id}>{String(h.column.columnDef.header)}</th>
            ))}
            <th />
          </tr>
        </thead>
        <tbody>
          {table.getRowModel().rows.map((r) => (
            <tr key={r.original.id}>
              {r.getVisibleCells().map((c) => (
                <td
                  key={c.id}
                  className={
                    c.column.id === "request_number" ? "data-table__number" : ""
                  }
                >
                  {flexRender(c.column.columnDef.cell, c.getContext())}
                </td>
              ))}
              <td>
                <Link
                  className="data-table__details"
                  to={"/" + kind + "/" + r.original.id}
                >
                  {t("التفاصيل", "Details")}
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  ) : (
    <p className="data-table__empty">{t("لا توجد نتائج", "No results")}</p>
  );
}
