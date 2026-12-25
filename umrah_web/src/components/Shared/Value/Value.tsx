import { CustomerName } from "@/components/Shared/CustomerName/CustomerName";
import { ContractTitle } from "@/components/Shared/ContractTitle/ContractTitle";
import { useLabel } from "@/locales/labels";
import "./Value.css";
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
    return (
      <bdi className="passport-mask">••••{v.length > 4 ? v.slice(-3) : ""}</bdi>
    );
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
