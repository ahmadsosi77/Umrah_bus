import { type ComponentProps } from "react";
import { LoaderCircle } from "lucide-react";
import "./Button.css";
export function Button({
  tone = "primary",
  loading,
  className,
  children,
  ...props
}: ComponentProps<"button"> & {
  tone?: "primary" | "secondary" | "danger" | "ghost" | "premium" | "success";
  loading?: boolean;
}) {
  return (
    <button
      {...props}
      disabled={props.disabled || loading}
      className={["btn", tone, className].filter(Boolean).join(" ")}
    >
      {loading ? <LoaderCircle className="button__loader" /> : children}
    </button>
  );
}
