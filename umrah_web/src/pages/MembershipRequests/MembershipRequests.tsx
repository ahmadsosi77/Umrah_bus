import RecordList from "@/components/Shared/RecordList/RecordList";
import "./MembershipRequests.css";
export default function MembershipRequests() {
  return <RecordList className="membership-requests" kind="agents" pending />;
}
