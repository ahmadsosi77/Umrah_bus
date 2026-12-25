import { Field } from "@/components/Shared/Field/Field";
import { useText } from "@/hooks/useText";
import { useLabel } from "@/locales/labels";
import { fields } from "@/utils/records";
import type { Row } from "@/types/models";
import "./RecordFields.css";
export default function RecordFields({
  kind,
  row: r,
  today,
}: {
  kind: string;
  row: Row;
  today: string;
}) {
  const t = useText(),
    l = useLabel();
  const keys =
    kind === "employees" && r.id
      ? ["full_name", "phone"]
      : fields[kind]?.split(" ") || [];
  return (
    <div className="record-fields">
      {keys.map((k) => {
        const props = {
          name: k,
          max: k === "date_of_birth" ? today : undefined,
          defaultValue: String(r[k] ?? ""),
          required:
            !["description", "notes", "address"].includes(k) &&
            (kind === "customers"
              ? k === "full_name"
              : kind === "settings"
                ? k === "name"
                : true),
        };
        return k === "gender" ? (
          <label key={k}>
            {l(k)}
            <select {...props}>
              <option value="">—</option>
              {["male", "female", "unspecified"].map((v) => (
                <option key={v} value={v}>
                  {l(v)}
                </option>
              ))}
            </select>
          </label>
        ) : ["notes", "description"].includes(k) ? (
          <label key={k}>
            {l(k)}
            <textarea {...props} />
          </label>
        ) : (
          <Field
            key={k}
            label={
              k === "name" && kind !== "settings"
                ? t("اسم المستخدم", "Username")
                : l(k)
            }
            {...props}
            type={
              k.includes("date")
                ? "date"
                : k === "email"
                  ? "email"
                  : k === "phone"
                    ? "tel"
                    : "text"
            }
          />
        );
      })}
    </div>
  );
}
