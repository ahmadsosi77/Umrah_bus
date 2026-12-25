import {
  getCoreRowModel,
  useReactTable,
  flexRender,
} from "@tanstack/react-table";
import { Link } from "react-router-dom";
import { cols, flatten, useData, useLabel, type Row } from "./data";
import { useText } from "./core";
function CustomerName({ id }: { id: string }) {
  const q = useData<Row>("customers/" + id + "/");
  return <Link to={"/customers/" + id}>{String(q.data?.full_name || id)}</Link>;
}
function ContractTitle({ id }: { id: string }) {
  const q = useData<Row>("contracts/" + id + "/");
  return (
    <Link to={"/contracts/" + id}>
      {String(q.data?.title || id.slice(0, 8))}
    </Link>
  );
}
export function Value({ field, value }: { field: string; value: unknown }) {
  const l = useLabel();
  if (field === "current_document_id") return l(String(!!value));
  if (value == null || value === "") return "—";
  const v = String(value);
  if (field === "contract") return <ContractTitle id={v} />;
  if (field === "agent" || field === "created_by" || field === "reviewed_by")
    return <bdi title={v}>{v.slice(0, 8)}…</bdi>;
  if (field === "customer") return <CustomerName id={v} />;
  if (field === "passport_number")
    return <bdi dir="ltr">••••{v.length > 4 ? v.slice(-3) : ""}</bdi>;
  if (typeof value === "boolean" || field === "status")
    return <span className={"badge " + v}>{l(v)}</span>;
  if (["gender", "role"].includes(field)) return l(v);
  return (
    <bdi dir={field === "phone" ? "ltr" : "auto"}>
      {v.includes("T") && /^\d{4}-/.test(v)
        ? new Date(v).toLocaleString(document.documentElement.lang, {
            timeZone: "Asia/Damascus",
          })
        : v}
    </bdi>
  );
}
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
    <div className="overflow-auto" tabIndex={0}>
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
                    c.column.id === "request_number" ? "max-w-52 truncate" : ""
                  }
                >
                  {flexRender(c.column.columnDef.cell, c.getContext())}
                </td>
              ))}
              <td>
                <Link
                  className="font-semibold"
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
    <p className="py-10 text-center">{t("لا توجد نتائج", "No results")}</p>
  );
}
