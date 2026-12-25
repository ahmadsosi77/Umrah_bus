import RecordDetails from "@/components/Shared/RecordDetails/RecordDetails";
import "./AddContract.css";
export default function AddContract() {
  return (
    <RecordDetails className="add-contract" kind="contracts" editing creating />
  );
}
