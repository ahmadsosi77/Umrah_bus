import { Link } from "react-router-dom";
import { type Row } from "@/types/models";
import { useData } from "@/hooks/useData";
import { recordPath } from "@/api/records";
import "./CustomerName.css";
export function CustomerName({ id }: { id: string }) {
  const q = useData<Row>(recordPath("customers", id));
  return (
    <Link className="customers-reference" to={"/customers/" + id}>
      {String(q.data?.full_name || id)}
    </Link>
  );
}
