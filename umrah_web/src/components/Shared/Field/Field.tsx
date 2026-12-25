import { useState, type ComponentProps } from "react";
import { Eye, EyeOff } from "lucide-react";
import { useText } from "@/hooks/useText";
import "./Field.css";
export function Field({
  label,
  ...p
}: ComponentProps<"input"> & { label: string }) {
  const [show, set] = useState(false),
    t = useText();
  return (
    <label>
      {label}
      <span className="field__control">
        <input {...p} type={show ? "text" : p.type} />
        {p.type === "password" && (
          <button
            className="eye"
            aria-label={t("إظهار أو إخفاء", "Toggle visibility")}
            type="button"
            onClick={() => set(!show)}
          >
            {show ? <EyeOff /> : <Eye />}
          </button>
        )}
      </span>
    </label>
  );
}
