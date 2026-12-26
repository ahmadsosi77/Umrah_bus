import type { Row } from "@/types/models";
export const fields: Record<string, string> = {
  employees: "name full_name email phone",
  settings: "name email phone address description",
  profile: "name full_name phone",
  contracts: "contract_number title start_date end_date notes",
  customers: "full_name nationality gender date_of_birth phone email notes",
};
export const cols: Record<string, string> = {
  employees: "full_name name email phone is_active",
  agents: "full_name email phone status requested_at",
  contracts: "contract_number title start_date end_date is_active eligible",
  customers:
    "full_name nationality phone gender date_of_birth agent_name is_active",
  passports:
    "customer passport_number nationality issuing_country expiry_date current_document_id",
  "travel-requests":
    "request_number agent_name contract traveler_count departure_date return_date status created_at",
};
export function flatten(r: Row): Row {
  return r.agent && typeof r.agent === "object"
    ? { ...r, ...r.agent, id: r.id, agent: r.agent.id }
    : r;
}
