import RecordDetails from "@/components/Shared/RecordDetails/RecordDetails";
import "./AddEmployee.css";
export default function AddEmployee() {
  return (
    <RecordDetails className="add-employee" kind="employees" editing creating />
  );
}
