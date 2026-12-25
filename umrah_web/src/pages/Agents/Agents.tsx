import RecordList from "@/components/Shared/RecordList/RecordList";
import "./Agents.css";
export default function Agents() {
  return (
    <RecordList
      choices={["pending", "approved", "rejected", "suspended"]}
      className="agents"
      kind="agents"
    />
  );
}
