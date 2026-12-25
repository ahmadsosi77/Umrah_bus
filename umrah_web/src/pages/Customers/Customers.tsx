import RecordList from "@/components/Shared/RecordList/RecordList";
import "./Customers.css";
export default function Customers() {
  return (
    <RecordList
      filter="is_active"
      choices={["true", "false"]}
      className="customers"
      kind="customers"
    />
  );
}
