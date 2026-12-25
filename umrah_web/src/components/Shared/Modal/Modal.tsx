import { type ReactNode } from "react";
import { X } from "lucide-react";
import { Dialog } from "radix-ui";
import { useText } from "@/hooks/useText";
import "./Modal.css";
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
