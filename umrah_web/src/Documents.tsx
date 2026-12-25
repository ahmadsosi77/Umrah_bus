import { useEffect, useState } from "react";
import {
  ZoomIn,
  ZoomOut,
  RotateCw,
  RotateCcw,
  Maximize,
  Minimize,
  RefreshCcw,
  ArrowLeft,
  ArrowRight,
} from "lucide-react";
import { Button, Modal } from "./ui";
import { api, useText } from "./core";
import { useData, type Row } from "./data";
function ImagePanel({ id }: { id: string }) {
  const [src, set] = useState(""),
    [scale, zoom] = useState(1),
    [angle, rotate] = useState(0),
    t = useText();
  useEffect(() => {
    const c = new AbortController();
    let url = "";
    api
      .get<Blob>("passports/documents/" + id + "/download/", {
        responseType: "blob",
        signal: c.signal,
      })
      .then(({ data }) => {
        if (!c.signal.aborted) {
          if (!["image/png", "image/jpeg"].includes(data.type)) throw Error();
          url = URL.createObjectURL(data);
          set(url);
        }
      })
      .catch(() => {
        if (!c.signal.aborted) set("error");
      });
    return () => {
      c.abort();
      if (url) URL.revokeObjectURL(url);
    };
  }, [id]);
  const buttons = [
    [
      ZoomIn,
      t("تكبير", "Zoom in"),
      () => zoom((s) => Math.min(s + 0.25, 5)),
      "+",
    ],
    [
      ZoomOut,
      t("تصغير", "Zoom out"),
      () => zoom((s) => Math.max(s - 0.25, 0.25)),
      "-",
    ],
    [RotateCcw, t("يسار", "Rotate left"), () => rotate((a) => a - 90), "l"],
    [RotateCw, t("يمين", "Rotate right"), () => rotate((a) => a + 90), "r"],
    [
      RefreshCcw,
      t("إعادة ضبط", "Reset"),
      () => {
        rotate(0);
        zoom(1);
      },
      "0",
    ],
    [Minimize, t("ملاءمة", "Fit"), () => zoom(1), "f"],
    [
      Maximize,
      t("ملء الشاشة", "Fullscreen"),
      () =>
        document.fullscreenElement
          ? document.exitFullscreen()
          : document.querySelector(".viewer")?.requestFullscreen?.(),
      "m",
    ],
  ] as const;
  useEffect(() => {
    function key(e: KeyboardEvent) {
      buttons.find((b) => b[3] === e.key)?.[2]();
    }
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  });
  return (
    <>
      <div className="row justify-center">
        {buttons.map(([I, name, click]) => (
          <button key={name} title={name} aria-label={name} onClick={click}>
            <I />
          </button>
        ))}
      </div>
      <div className="overflow-auto flex-1 grid">
        {src === "error" ? (
          t("تعذّر عرض الصورة", "Image unavailable")
        ) : src ? (
          <img
            className="m-auto object-contain max-w-none"
            alt={t("مستند السفر", "Travel document")}
            src={src}
            style={{
              width: scale * (angle % 180 ? 50 : 82) + "vw",
              height: scale * 60 + "dvh",
              transform: "rotate(" + angle + "deg)",
            }}
          />
        ) : (
          "…"
        )}
      </div>
    </>
  );
}
export default function Documents({
  row,
  request,
  only = false,
}: {
  row: Row;
  request: boolean;
  only?: boolean;
}) {
  const q = useData<Row[]>(
      "travel-requests/" + row.id + "/customers/",
      {},
      request,
    ),
    t = useText(),
    [index, set] = useState(-1);
  const owner = useData<Row>("customers/" + row.customer + "/", {}, !request);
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
    <section className="mt-5">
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
          <header className="py-3 border-b border-border" key={r.id}>
            <strong>{String(r.full_name)}</strong>
            {String(r.nationality || "")}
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
          <div dir="ltr" className="row justify-center">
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
