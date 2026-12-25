import { Button } from "@/components/Shared/Button/Button";
import { AuthLayout } from "@/components/Layout/AuthLayout/AuthLayout";
import { Field } from "@/components/Shared/Field/Field";
import { Modal } from "@/components/Shared/Modal/Modal";
import Layout from "@/components/Layout/Layout/Layout";
import { useState } from "react";
import { toast } from "sonner";
import { useText } from "@/hooks/useText";
import "./Preview.css";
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
        <div className="action-group">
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
        <div className="action-group">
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
              <div className={"preview__swatch preview__swatch--" + c} />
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
          <label className="action-group">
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
