import { useState, type ComponentProps, type ReactNode } from "react";
import { Dialog } from "radix-ui";
import { cva } from "class-variance-authority";
import { cn } from "./utils";
import { Eye, EyeOff, X, Globe, LoaderCircle } from "lucide-react";
import { change, useText } from "./core";
const styles = cva("btn", {
  variants: {
    tone: {
      primary: "primary",
      secondary: "secondary",
      danger: "danger",
      ghost: "ghost",
      premium: "premium",
      success: "success",
    },
  },
});
export function Button({
  tone = "primary",
  loading,
  className,
  children,
  ...props
}: ComponentProps<"button"> & {
  tone?: NonNullable<Parameters<typeof styles>[0]>["tone"];
  loading?: boolean;
}) {
  return (
    <button
      {...props}
      disabled={props.disabled || loading}
      className={cn(styles({ tone }), className)}
    >
      {loading ? <LoaderCircle className="animate-spin" /> : children}
    </button>
  );
}
export function Language() {
  const t = useText();
  return (
    <Button tone="ghost" onClick={change}>
      <Globe />
      {t("English", "العربية")}
    </Button>
  );
}
export function Brand() {
  const t = useText();
  return <strong className="brand">{t("عمرة باص", "Umrah Bus")}</strong>;
}
export function AppBackground({
  children,
  mode = "dashboard",
}: {
  children: ReactNode;
  mode?: string;
}) {
  return <div className={"background " + mode}>{children}</div>;
}
export function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <AppBackground mode="auth">
      <section>
        <header>
          <Brand />
          <Language />
        </header>
        {children}
      </section>
    </AppBackground>
  );
}
export function Field({
  label,
  ...p
}: ComponentProps<"input"> & { label: string }) {
  const [show, set] = useState(false),
    t = useText();
  return (
    <label>
      {label}
      <span className="relative block">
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
export function Modal({
  title,
  children,
  close,
  kind = "",
}: {
  title: string;
  children: ReactNode;
  close: () => void;
  kind?: string;
}) {
  const t = useText();
  return (
    <Dialog.Root open onOpenChange={close}>
      <Dialog.Portal>
        <Dialog.Overlay className="veil" />
        <Dialog.Content
          aria-describedby={undefined}
          className={"modal " + kind}
        >
          <header>
            <Dialog.Title>{title}</Dialog.Title>
            <Dialog.Close aria-label={t("إغلاق", "Close")}>
              <X />
            </Dialog.Close>
          </header>
          {children}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
