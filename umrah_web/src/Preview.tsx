import { useState } from "react";
import { toast } from "sonner";
import { AuthLayout, Button, Field, Modal } from "./ui";
import { useText } from "./core";
import Layout from "./Layout";
export default function Preview() {
  const t = useText(),
    [admin, set] = useState(true),
    [open, show] = useState(false),
    name = t("معاينة التصميم", "Design preview");
  if (location.pathname.endsWith("auth-layout"))
    return (
      <AuthLayout>
        <h1>{name}</h1>
      </AuthLayout>
    );
  return (
    <Layout
      user={{
        id: "preview",
        role: admin ? "admin" : "user",
        full_name: name,
        name,
      }}
    >
      <section className="stack">
        <h1>{name}</h1>
        <Button onClick={() => set(!admin)}>
          {admin
            ? t("عرض الموظف", "Employee view")
            : t("عرض المدير", "Admin view")}
        </Button>
        <div className="row">
          {(
            [
              "primary",
              "secondary",
              "danger",
              "success",
              "premium",
              "ghost",
            ] as const
          ).map((tone) => (
            <Button key={tone} tone={tone} onClick={() => show(true)}>
              {tone}
            </Button>
          ))}
          <Button loading />
          <Button disabled>—</Button>
        </div>
        <Field label={t("بحث", "Search")} />
        <Field type="password" label={t("كلمة المرور", "Password")} />
        <div className="row">
          {[
            "primary",
            "midnight",
            "violet",
            "rose",
            "gold",
            "champagne",
            "ivory",
            "success",
            "danger",
          ].map((c) => (
            <div key={c}>
              <div
                className="h-8 rounded"
                style={{ background: "var(--color-" + c + ")" }}
              />
              {c}
            </div>
          ))}
        </div>
        <div className="fields">
          <Field type="date" label={t("التاريخ", "Date")} />
          <label>
            {t("الحالة", "Status")}
            <select>
              <option>{t("الكل", "All")}</option>
            </select>
          </label>
          <label className="row">
            <input type="checkbox" />
            {t("نشط", "Active")}
          </label>
        </div>
        <span className="badge approved">{t("مقبول", "Approved")}</span>
        {open && (
          <Modal title={name} close={() => show(false)}>
            <Button
              onClick={() => {
                toast.success(name);
                show(false);
              }}
            >
              {t("تأكيد", "Confirm")}
            </Button>
          </Modal>
        )}
      </section>
    </Layout>
  );
}
