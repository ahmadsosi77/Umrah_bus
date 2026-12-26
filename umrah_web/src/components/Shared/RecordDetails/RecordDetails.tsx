import RecordFields from "@/components/Shared/RecordFields/RecordFields";
import { Button } from "@/components/Shared/Button/Button";
import { Field } from "@/components/Shared/Field/Field";
import { Modal } from "@/components/Shared/Modal/Modal";
import { Value } from "@/components/Shared/Value/Value";
import { CustomerPassports } from "@/components/Customers/CustomerPassports/CustomerPassports";
import Documents from "@/components/Passports/Documents/Documents";
import { useState, useRef } from "react";
import {
  Link,
  useNavigate,
  useParams,
  useBeforeUnload,
  useBlocker,
} from "react-router-dom";
import { Tabs } from "radix-ui";
import { toast } from "sonner";
import { type Row } from "@/types/models";
import { useSession } from "@/context/Session";
import { useText } from "@/hooks/useText";
import { useLabel } from "@/locales/labels";
import { useData } from "@/hooks/useData";
import { recordPath, saveRecord } from "@/api/records";
import { query, message } from "@/api/axios";
import { fields, flatten } from "@/utils/records";
import axios from "axios";
import "./RecordDetails.css";
export default function RecordDetails({
  kind,
  editing = false,
  creating = false,
  className,
}: {
  kind: string;
  editing?: boolean;
  creating?: boolean;
  className: string;
}) {
  const { id } = useParams(),
    { user, refresh } = useSession();
  const path = recordPath(kind, id),
    record = useData<Row>(path, {}, !creating);
  const row = record.data ?? { id: "" },
    mutable =
      !!fields[kind] &&
      (user?.role === "admin" || kind === "customers" || kind === "profile");
  const t = useText(),
    l = useLabel(),
    go = useNavigate(),
    dirty = useRef(false),
    [tab, select] = useState("info"),
    [edit, set] = useState(editing),
    [action, ask] = useState(""),
    [busy, wait] = useState(false),
    [error, fail] = useState("");
  useBlocker(
    ({ currentLocation, nextLocation }) =>
      dirty.current &&
      nextLocation.pathname !== currentLocation.pathname &&
      !window.confirm(t("تجاهل التعديلات؟", "Discard changes?")),
  );
  useBeforeUnload((e) => {
    if (dirty.current) e.preventDefault();
  });
  const r = flatten(row),
    single = ["settings", "profile"].includes(kind),
    base = "/" + kind + "/" + r.id;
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
      const result = await saveRecord(path, body, action, !!r.id);
      await query.invalidateQueries();
      toast.success(t("تم الحفظ", "Saved"));
      dirty.current = false;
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
            (![
              "id",
              "agent",
              "current_document_id",
              "passport_document_id",
            ].includes(k) &&
              typeof v !== "object") ||
            (v === null && k !== "agent" && !k.endsWith("_id")),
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
  if (!creating && record.error)
    return (
      <section role="alert">
        {message(record.error)}{" "}
        <Button onClick={() => record.refetch()}>
          {t("إعادة المحاولة", "Retry")}
        </Button>
      </section>
    );
  if (!creating && !record.data) return <section>…</section>;
  if (edit)
    return (
      <section className={"glass-panel " + className}>
        <form
          onChange={() => {
            dirty.current = true;
          }}
          onSubmit={(e) => {
            e.preventDefault();
            void save(e.currentTarget);
          }}
        >
          <h2>{r.id ? t("تعديل", "Edit") : t("إضافة جديد", "Add new")}</h2>
          <RecordFields kind={kind} row={r} today={today} />
          {alert}
          <div className="action-group">
            <Button loading={busy}>{t("حفظ", "Save")}</Button>
            <Button
              type="button"
              tone="ghost"
              onClick={() => {
                if (
                  dirty.current &&
                  !window.confirm(t("تجاهل التعديلات؟", "Discard changes?"))
                )
                  return;
                dirty.current = false;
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
      <section className={"glass-panel " + className}>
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
          <div className="action-group">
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
              <>
                <Link to={"/travel-requests?customer_id=" + r.id}>
                  {t("سجل طلبات العمرة", "Request history")}
                </Link>
                <Link to={"/passports?customer_id=" + r.id}>
                  {t("جوازات السفر", "Passports")}
                </Link>
              </>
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
            <Tabs.List className="action-group">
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
