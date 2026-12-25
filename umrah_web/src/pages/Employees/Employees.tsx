import RecordList from "@/components/Shared/RecordList/RecordList";
import "./Employees.css";
export default function Employees() {
  return (
    <RecordList
      filter="is_active"
      choices={["true", "false"]}
      className="employees"
      kind="employees"
    />
  );
}
