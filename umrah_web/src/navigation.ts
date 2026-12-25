import {
  House,
  ClipboardList,
  Users,
  BookUser,
  Files,
  Handshake,
  Contact,
  Settings,
  UserRound,
} from "lucide-react";
export const nav = [
  ["dashboard", "الرئيسية", "Home", House],
  ["travel-requests", "طلبات العمرة", "Umrah requests", ClipboardList],
  ["customers", "المعتمرون", "Travelers", Users],
  ["passports", "جوازات السفر", "Passports", BookUser],
  ["contracts", "العقود", "Contracts", Files],
  ["agents", "الوكلاء", "Agents", Handshake, true],
  ["employees", "الموظفون", "Employees", Contact, true],
  ["settings/company", "إعدادات الشركة", "Company settings", Settings, true],
  ["profile", "الملف الشخصي", "Profile", UserRound],
] as const;
export const endpoints: Record<string, string> = {
  profile: "users/me/",
  settings: "companies/my-company/",
  employees: "companies/employees/",
  agents: "companies/memberships/",
};
