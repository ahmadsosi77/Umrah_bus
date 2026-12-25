import { useState, useEffect } from "react";
import {
  ZoomIn,
  ZoomOut,
  RotateCw,
  RotateCcw,
  Maximize,
  Minimize,
  RefreshCcw,
} from "lucide-react";
import { useText } from "@/hooks/useText";
import { downloadDocument } from "@/api/passports";
import "./ImagePanel.css";
export function ImagePanel({ id }: { id: string }) {
  const [src, set] = useState(""),
    [scale, zoom] = useState(1),
    [angle, rotate] = useState(0),
    t = useText();
  useEffect(() => {
    const c = new AbortController();
    let url = "";
    downloadDocument(id, c.signal)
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
      <div className="action-group image-panel__tools">
        {buttons.map(([I, name, click]) => (
          <button key={name} title={name} aria-label={name} onClick={click}>
            <I />
          </button>
        ))}
      </div>
      <div className="image-panel">
        {src === "error" ? (
          t("تعذّر عرض الصورة", "Image unavailable")
        ) : src ? (
          <img
            className="image-panel__image"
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
