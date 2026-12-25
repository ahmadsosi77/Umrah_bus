import RecordList from "@/components/Shared/RecordList/RecordList";
import "./Contracts.css";
export default function Contracts() {
  return (
    <RecordList
      filter="is_active"
      choices={["true", "false"]}
      extraFilters={["departure_date", "return_date"]}
      className="contracts"
      kind="contracts"
    />
  );
}
