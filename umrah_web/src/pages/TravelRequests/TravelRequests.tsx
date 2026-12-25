import RecordList from "@/components/Shared/RecordList/RecordList";
import "./TravelRequests.css";
export default function TravelRequests() {
  return (
    <RecordList
      choices={["draft", "submitted"]}
      extraFilters={[
        "departure_date",
        "return_date",
        "agent_id",
        "contract_id",
      ]}
      className="travel-requests"
      kind="travel-requests"
    />
  );
}
