import RecordDetails from "@/components/Shared/RecordDetails/RecordDetails";
import "./AddCustomer.css";
export default function AddCustomer() {
  return (
    <RecordDetails className="add-customer" kind="customers" editing creating />
  );
}
