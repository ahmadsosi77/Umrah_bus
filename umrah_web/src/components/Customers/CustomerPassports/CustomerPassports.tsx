import Table from "@/components/Shared/Table/Table";
import { type Page, type Row } from "@/types/models";
import { useData } from "@/hooks/useData";
import { url } from "@/api/records";
import { message } from "@/api/axios";
import "./CustomerPassports.css";
export function CustomerPassports({ id }: { id: string }) {
  const q = useData<Page<Row>>(url("passports"), { customer_id: id });
  return q.data ? (
    <Table rows={q.data.results} kind="passports" />
  ) : q.error ? (
    <p className="customer-passports__error" role="alert">
      {message(q.error)}
    </p>
  ) : (
    "…"
  );
}
