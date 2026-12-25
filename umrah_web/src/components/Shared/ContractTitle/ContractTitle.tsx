import { Link } from "react-router-dom";
import { type Row } from "@/types/models";
import { useData } from "@/hooks/useData";
import { recordPath } from "@/api/records";
import "./ContractTitle.css";
export function ContractTitle({ id }: { id: string }) {
  const q = useData<Row>(recordPath("contracts", id));
  return (
    <Link className="contracts-reference" to={"/contracts/" + id}>
      {String(q.data?.title || id.slice(0, 8))}
    </Link>
  );
}
