import { type ReactNode } from "react";
import "./AppBackground.css";
export function AppBackground({
  children,
  mode = "dashboard",
}: {
  children: ReactNode;
  mode?: string;
}) {
  return <div className={"background " + mode}>{children}</div>;
}
