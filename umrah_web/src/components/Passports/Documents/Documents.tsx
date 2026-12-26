import { Button } from "@/components/Shared/Button/Button";
import { Modal } from "@/components/Shared/Modal/Modal";
import { ImagePanel } from "@/components/Passports/ImagePanel/ImagePanel";
import { useState, useEffect } from "react";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { type Row } from "@/types/models";
import { useText } from "@/hooks/useText";
import { useData } from "@/hooks/useData";
import { recordPath, travelerPath } from "@/api/records";
import "./Documents.css";
export default function Documents({
  row,
  request,
  only = false,
}: {
  row: Row;
  request: boolean;
  only?: boolean;
}) {
  const q = useData<Row[]>(travelerPath(row.id), {}, request),
    t = useText(),
    [index, set] = useState(-1);
  const owner = useData<Row>(
    recordPath("customers", String(row.customer)),
    {},
    !request,
  );
  const rows: Row[] = request
    ? q.data || []
    : [
        {
          id: row.id,
          full_name: owner.data?.full_name || t("جواز السفر", "Passport"),
          passport_document_id: row.current_document_id,
        },
      ];
  const docs = rows.filter((r) => r.passport_document_id),
    current = docs[index];
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (e.key === "ArrowRight") set((i) => Math.min(i + 1, docs.length - 1));
      if (e.key === "ArrowLeft") set((i) => Math.max(i - 1, 0));
    }
    if (current) window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [current, docs.length]);
  return (
    <section className="documents">
      {q.isError ? (
        <Button onClick={() => q.refetch()}>
          {t("إعادة المحاولة", "Retry")}
        </Button>
      ) : request && q.isLoading ? (
        "…"
      ) : !(only ? docs : rows).length ? (
        t("لا توجد بيانات", "No records")
      ) : (
        (only ? docs : rows).map((r) => (
          <header className="documents__person" key={r.id}>
            <strong>{String(r.full_name)}</strong>
            {String(r.nationality || "")}
            {request && (
              <span>
                {t("تاريخ الميلاد", "Date of birth")} ·{" "}
                <bdi>{String(r.date_of_birth || "—")}</bdi>
              </span>
            )}
            {r.passport_document_id ? (
              <Button tone="secondary" onClick={() => set(docs.indexOf(r))}>
                {t("عرض المستند", "View document")}
              </Button>
            ) : (
              t("غير مرفق", "Missing")
            )}
          </header>
        ))
      )}
      {current && (
        <Modal
          kind="viewer"
          title={String(current.full_name)}
          close={() => set(-1)}
        >
          <ImagePanel key={index} id={String(current.passport_document_id)} />
          <div dir="ltr" className="action-group documents__controls">
            <button
              disabled={!index}
              aria-label={t("السابق", "Previous")}
              onClick={() => set(index - 1)}
            >
              <ArrowLeft />
            </button>
            {index + 1} / {docs.length}
            <button
              disabled={index === docs.length - 1}
              aria-label={t("التالي", "Next")}
              onClick={() => set(index + 1)}
            >
              <ArrowRight />
            </button>
          </div>
        </Modal>
      )}
    </section>
  );
}
