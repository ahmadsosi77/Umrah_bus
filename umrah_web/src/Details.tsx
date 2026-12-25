import { Tabs } from "radix-ui";
import axios from "axios";
import { useBeforeUnload } from "react-router-dom";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { api, query, message, useText } from "./core";
import { fields, flatten, useLabel, type Row } from "./data";
import { useData } from "./data";
import type { Page } from "./core";
import Table, { Value } from "./Table";
import { Button, Field, Modal } from "./ui";
import Documents from "./Documents";
export default function Details({
  kind,
  row,
  path,
  editing,
  mutable,

  refresh,
}: {
  kind: string;
  row: Row;
  path: string;
  editing: boolean;
  mutable: boolean;

  refresh: () => void;
}) {
  const t = useText(),
    l = useLabel(),
    go = useNavigate(),
    [dirty, mark] = useState(false),
    [tab, select] = useState("info"),
    [edit, set] = useState(editing),
    [action, ask] = useState(""),
    [busy, wait] = useState(false),
    [error, fail] = useState("");
  useBeforeUnload((e) => {
    if (dirty) e.preventDefault();
  });
  const r = flatten(row),
    single = ["settings", "profile"].includes(kind),
    base = "/" + kind + "/" + r.id;
  const keys =
    kind === "employees" && r.id
      ? ["full_name", "phone"]
      : fields[kind]?.split(" ") || [];
  const actions =
    kind === "agents"
      ? (
          {
            pending: ["approve", "reject"],
            approved: ["suspend"],
            suspended: ["reactivate"],
          } as Record<string, string[]>
        )[String(r.status)] || []
      : mutable && !single
        ? [
            kind === "customers"
              ? r.is_active
                ? "archive"
                : "reactivate"
              : r.is_active
                ? "deactivate"
                : "activate",
          ]
        : [];
  async function save(form: HTMLFormElement) {
    const body = Object.fromEntries(new FormData(form));
    if (body.end_date < body.start_date)
      return fail(t("تاريخ الانتهاء يسبق البداية", "End precedes start"));
    if (body.date_of_birth === "") Reflect.set(body, "date_of_birth", null);
    wait(true);
    fail("");
    try {
      const result = action
        ? await api.post(path + action + "/", body)
        : r.id
          ? await api.patch(path, body)
          : await api.post(path, body);
      await query.invalidateQueries();
      toast.success(t("تم الحفظ", "Saved"));
      mark(false);
      ask("");
      set(false);
      if (single) refresh();
      else if (!action)
        go("/" + kind + "/" + (r.id || result.data.id), { replace: true });
    } catch (e) {
      const fields = axios.isAxiosError(e) ? e.response?.data?.fields : null;
      fail(
        fields && Object.keys(fields).length
          ? Object.entries(fields)
              .map(([key, value]) => l(key) + " — " + String(value))
              .join(" · ")
          : message(e),
      );
    } finally {
      wait(false);
    }
  }
  const today = new Date().toLocaleDateString("sv-SE", {
    timeZone: "Asia/Damascus",
  });
  const alert = error && <div role="alert">{error}</div>;
  const info = (
    <dl>
      {single && kind === "profile" && (
        <div>
          <dt>{l("company")}</dt>
          <dd>
            {
              (r.company_relationship as { company?: { name: string } })
                ?.company?.name
            }
          </dd>
        </div>
      )}
      {Object.entries(r)
        .filter(
          ([k, v]) =>
            (!["id", "current_document_id", "passport_document_id"].includes(
              k,
            ) &&
              typeof v !== "object") ||
            (v === null && !k.endsWith("_id")),
        )
        .map(([k, v]) => (
          <div key={k}>
            <dt>{l(k)}</dt>
            <dd>
              <Value field={k} value={v} />
            </dd>
          </div>
        ))}
    </dl>
  );
  if (edit)
    return (
      <section>
        <form
          onChange={() => mark(true)}
          onSubmit={(e) => {
            e.preventDefault();
            void save(e.currentTarget);
          }}
        >
          <h2>{r.id ? t("تعديل", "Edit") : t("إضافة جديد", "Add new")}</h2>
          <div className="fields">
            {keys.map((k) => {
              const props = {
                name: k,
                max: k === "date_of_birth" ? today : undefined,
                defaultValue: String(r[k] ?? ""),
                required:
                  !["description", "notes", "address"].includes(k) &&
                  (kind === "customers"
                    ? k === "full_name"
                    : kind === "settings"
                      ? k === "name"
                      : true),
              };
              return k === "gender" ? (
                <label key={k}>
                  {l(k)}
                  <select {...props}>
                    <option value="">—</option>
                    {["male", "female", "unspecified"].map((v) => (
                      <option key={v} value={v}>
                        {l(v)}
                      </option>
                    ))}
                  </select>
                </label>
              ) : ["notes", "description"].includes(k) ? (
                <label key={k}>
                  {l(k)}
                  <textarea {...props} />
                </label>
              ) : (
                <Field
                  key={k}
                  label={
                    k === "name" && kind !== "settings"
                      ? t("اسم المستخدم", "Username")
                      : l(k)
                  }
                  {...props}
                  type={
                    k.includes("date")
                      ? "date"
                      : k === "email"
                        ? "email"
                        : k === "phone"
                          ? "tel"
                          : "text"
                  }
                />
              );
            })}
          </div>
          {alert}
          <div className="row">
            <Button loading={busy}>{t("حفظ", "Save")}</Button>
            <Button
              type="button"
              tone="ghost"
              onClick={() => {
                if (
                  dirty &&
                  !window.confirm(t("تجاهل التعديلات؟", "Discard changes?"))
                )
                  return;
                mark(false);
                fail("");
                if (single) set(false);
                else go(r.id ? base : "/" + kind);
              }}
            >
              {t("إلغاء", "Cancel")}
            </Button>
          </div>
        </form>
      </section>
    );
  return (
    <>
      <section className="stack">
        <header>
          <h2>
            {String(
              r.request_number ||
                r.full_name ||
                r.title ||
                r.name ||
                t("التفاصيل", "Details"),
            )}
          </h2>
          <div className="row">
            {!single && <Link to={"/" + kind}>{t("القائمة", "List")}</Link>}
            {mutable && (
              <Button onClick={() => (single ? set(true) : go(base + "/edit"))}>
                {t("تعديل", "Edit")}
              </Button>
            )}
            {kind === "profile" && (
              <Link to="/profile/change-password">
                {t("تغيير كلمة المرور", "Change password")}
              </Link>
            )}
            {kind === "agents" && typeof r.agent === "string" && (
              <Link to={"/travel-requests?agent_id=" + r.agent}>
                {t("طلبات العمرة", "Requests")}
              </Link>
            )}
            {kind === "customers" && (
              <Link to={"/passports?customer_id=" + r.id}>
                {t("جوازات السفر", "Passports")}
              </Link>
            )}
            {actions.map((a) => (
              <Button
                key={a}
                tone={
                  ["reject", "archive", "deactivate", "suspend"].includes(a)
                    ? "danger"
                    : "secondary"
                }
                onClick={() => {
                  fail("");
                  ask(a);
                }}
              >
                {l(a)}
              </Button>
            ))}
          </div>
        </header>
        {kind === "contracts" && (
          <span className="badge">
            {String(r.end_date) < today
              ? t("منتهي", "Expired")
              : String(r.start_date) > today
                ? t("قادم", "Upcoming")
                : t("ضمن مدة العقد", "Within contract dates")}
          </span>
        )}
        {["travel-requests", "customers"].includes(kind) ? (
          <Tabs.Root
            dir={document.documentElement.dir === "rtl" ? "rtl" : "ltr"}
            value={tab}
            onValueChange={select}
          >
            <Tabs.List className="row">
              {(kind === "customers"
                ? ["info", "docs"]
                : ["info", "people", "docs"]
              ).map((k) => (
                <Tabs.Trigger
                  key={k}
                  className={"btn " + (k === tab ? "primary" : "secondary")}
                  value={k}
                >
                  {k === "docs"
                    ? t("جوازات السفر", "Passports")
                    : k === "people"
                      ? t("المعتمرون", "Travelers")
                      : kind === "customers"
                        ? t("البيانات الشخصية", "Personal information")
                        : t("معلومات الطلب", "Request information")}
                </Tabs.Trigger>
              ))}
            </Tabs.List>
            <Tabs.Content value="info">{info}</Tabs.Content>
            {kind === "travel-requests" && (
              <Tabs.Content value="people">
                <Documents row={r} request />
              </Tabs.Content>
            )}
            <Tabs.Content value="docs">
              {kind === "customers" ? (
                <CustomerPassports id={r.id} />
              ) : (
                <Documents row={r} request only />
              )}
            </Tabs.Content>
          </Tabs.Root>
        ) : (
          info
        )}
        {action && (
          <Modal title={l(action)} close={() => ask("")}>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                void save(e.currentTarget);
              }}
            >
              {action === "reject" && (
                <Field required label={l("rejection_reason")} name="reason" />
              )}
              {alert}
              <Button loading={busy}>{t("تأكيد", "Confirm")}</Button>
            </form>
          </Modal>
        )}
      </section>
      {kind === "passports" && <Documents row={r} request={false} />}
    </>
  );
}
function CustomerPassports({ id }: { id: string }) {
  const q = useData<Page<Row>>("passports/", { customer_id: id });
  return q.data ? (
    <Table rows={q.data.results} kind="passports" />
  ) : q.error ? (
    <p role="alert">{message(q.error)}</p>
  ) : (
    "…"
  );
}
