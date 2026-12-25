import { useQuery } from "@tanstack/react-query";
import { api, useText } from "./core";
import { endpoints } from "./navigation";
export type Row = {
  id: string;
  agent?: string | Row;
  [field: string]: unknown;
};
export const url = (key: string) => endpoints[key] || key + "/";
export function useData<T>(
  path: string,
  params: Record<string, string> = {},
  enabled = true,
) {
  return useQuery({
    queryKey: [path, params],
    enabled,
    queryFn: async ({ signal }) =>
      (await api.get<T>(path, { params, signal })).data,
  });
}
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
  customers: "full_name nationality phone gender date_of_birth agent is_active",
  passports:
    "customer passport_number nationality issuing_country expiry_date current_document_id",
  "travel-requests":
    "request_number agent contract traveler_count departure_date return_date status created_at",
};
const labels: Record<string, string> = {
  name: "الاسم",
  full_name: "الاسم الكامل",
  email: "البريد الإلكتروني",
  phone: "الهاتف",
  address: "العنوان",
  description: "الوصف",
  contract_number: "رقم العقد",
  title: "العنوان",
  start_date: "تاريخ البدء",
  end_date: "تاريخ الانتهاء",
  notes: "ملاحظات",
  nationality: "الجنسية",
  gender: "الجنس",
  date_of_birth: "تاريخ الميلاد",
  is_active: "نشط",
  eligible: "متاح",
  customer: "المعتمر",
  passport_number: "رقم الجواز",
  issuing_country: "بلد الإصدار",
  expiry_date: "تاريخ الانتهاء",
  issue_date: "تاريخ الإصدار",
  current_document_id: "المستند",
  request_number: "رقم الطلب",
  agent: "الوكيل",
  traveler_count: "عدد المعتمرين",
  departure_date: "المغادرة",
  return_date: "العودة",
  status: "الحالة",
  requested_at: "تاريخ الطلب",
  reviewed_at: "تاريخ التدقيق",
  reviewed_by: "المراجع",
  rejection_reason: "سبب الرفض",
  role: "الدور",
  company: "الشركة",
  contract: "العقد",
  hotel_name: "الفندق",
  submitted_at: "تاريخ التقديم",
  created_at: "تاريخ الإنشاء",
  updated_at: "آخر تعديل",
  date_joined: "تاريخ الانضمام",
  email_verified: "البريد مؤكد",
  code: "الرمز",
  created_by: "المنشئ",
  approved: "مقبول",
  pending: "قيد الانتظار",
  suspended: "موقوف",
  rejected: "مرفوض",
  draft: "مسودة",
  submitted: "تم الإرسال",
  male: "ذكر",
  female: "أنثى",
  unspecified: "غير محدد",
  true: "نعم",
  false: "لا",
  admin: "مدير",
  user: "موظف",
  activate: "تفعيل",
  deactivate: "تعطيل",
  archive: "أرشفة",
  reactivate: "إعادة التفعيل",
  approve: "قبول",
  reject: "رفض",
  suspend: "إيقاف",
  customer_id: "معرّف المعتمر",
  agent_id: "معرّف الوكيل",
  contract_id: "معرّف العقد",
};
export function useLabel() {
  const t = useText();
  return (k: string) =>
    t(
      labels[k] || k,
      k.replaceAll("_", " ").replace(/^./, (s) => s.toUpperCase()),
    );
}
export function flatten(r: Row): Row {
  return r.agent && typeof r.agent === "object"
    ? { ...r, ...r.agent, id: r.id, agent: r.agent.id }
    : r;
}
