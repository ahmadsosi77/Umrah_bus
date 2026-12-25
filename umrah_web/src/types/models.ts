export type User = {
  id: string;
  name: string;
  full_name: string;
  is_active?: boolean;
  role: "admin" | "user" | "agent";
  company_relationship?: { kind: string; company?: { name: string } };
};
export type Page<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};
export type Row = {
  id: string;
  agent?: string | Row;
  [field: string]: unknown;
};
