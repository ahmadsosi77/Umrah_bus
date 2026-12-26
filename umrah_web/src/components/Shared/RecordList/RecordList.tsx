import { Button } from "@/components/Shared/Button/Button";
import { Field } from "@/components/Shared/Field/Field";
import Table from "@/components/Shared/Table/Table";
import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { type Page, type Row } from "@/types/models";
import { useSession } from "@/context/Session";
import { useText } from "@/hooks/useText";
import { useLabel } from "@/locales/labels";
import { useData } from "@/hooks/useData";
import { url, recordPath } from "@/api/records";
import { message } from "@/api/axios";
import { fields } from "@/utils/records";
import "./RecordList.css";
export default function RecordList({
  kind,
  pending = false,
  choices,
  filter = "status",
  extraFilters = [],
  className,
}: {
  kind: string;
  pending?: boolean;
  choices?: string[];
  filter?: "status" | "is_active";
  extraFilters?: string[];
  className: string;
}) {
  const { user } = useSession();
  const admin = user?.role === "admin";
  const t = useText(),
    l = useLabel(),
    [params, set] = useSearchParams();
  const path = url(kind);
  const [submitted, submit] = useState("");
  const filters: Record<string, string> = {};
  for (const k of [
    "page",
    "status",
    "gender",
    "is_active",
    "departure_date",
    "return_date",
    "agent_id",
    "customer_id",
    "expiring",
    "contract_id",
  ])
    if (params.get(k)) filters[k] = params.get(k)!;
  const uuid = "[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}";
  for (const key of ["agent_id", "contract_id", "customer_id"])
    if (!new RegExp("^" + uuid + "$").test(filters[key])) delete filters[key];
  if (submitted) filters.search = submitted;
  if (pending) filters.status = "pending";
  const list = useData<Page<Row>>(path, filters);
  const page = Number(filters.page || 1),
    customerId = filters.customer_id;
  const customer = useData<Row>(
    recordPath("customers", customerId),
    {},
    !!customerId,
  );
  const [term, input] = useState("");
  function update(k: string, v: string) {
    const next = new URLSearchParams(params);
    next.delete("page");

    if (v) next.set(k, v);
    else next.delete(k);
    set(next);
  }
  const mutable =
    !!fields[kind] && (admin || kind === "customers" || kind === "profile");
  if (list.error)
    return (
      <section role="alert">
        {
          <Button
            onClick={() => {
              input("");
              submit("");
              set({});
            }}
          >
            {t("مسح", "Clear")}
          </Button>
        }{" "}
        {message(list.error)}{" "}
        <Button onClick={() => list.refetch()}>
          {t("إعادة المحاولة", "Retry")}
        </Button>
      </section>
    );
  return (
    <section className={"glass-panel " + className}>
      <header>
        <h2>
          {pending
            ? t("طلبات الانضمام", "Membership requests")
            : t("السجلات", "Records")}{" "}
          · {list.data?.count ?? "…"}
        </h2>
        {mutable && (
          <Link className="btn primary" to={"/" + kind + "/new"}>
            {t("إضافة جديد", "Add new")}
          </Link>
        )}
        {kind === "agents" && (
          <Link to={pending ? "/agents" : "/agents/membership-requests"}>
            {pending
              ? t("جميع الوكلاء", "All agents")
              : t("طلبات الانضمام", "Membership requests")}
          </Link>
        )}
      </header>
      {customerId && (
        <strong>
          {t("المعتمر", "Traveler")} · {String(customer.data?.full_name || "…")}
        </strong>
      )}
      <form
        className="record-list__filters"
        onSubmit={(e) => {
          e.preventDefault();
          submit(term);
          update("page", "");
        }}
      >
        <Field
          type="search"
          label={
            kind === "passports"
              ? t(
                  "الاسم، رقم الجواز، الجنسية أو بلد الإصدار",
                  "Name, passport number, nationality or country",
                )
              : t("بحث", "Search")
          }
          value={term}
          onChange={(e) => input(e.target.value)}
        />
        {kind === "contracts" && (
          <label>
            {t("انتهاء العقد", "Expiry")}
            <select
              value={filters.expiring || ""}
              onChange={(e) => update("expiring", e.target.value)}
            >
              <option value="">{t("الكل", "All")}</option>
              <option value="true">
                {t(
                  "عقود نشطة تنتهي خلال 30 يوماً",
                  "Active contracts expiring within 30 days",
                )}
              </option>
            </select>
          </label>
        )}
        {!pending && choices && (
          <label>
            {l(filter)}
            <select
              value={filters[filter] || ""}
              onChange={(e) => update(filter, e.target.value)}
            >
              <option value="">{t("الكل", "All")}</option>
              {choices.map((v) => (
                <option key={v} value={v}>
                  {l(v)}
                </option>
              ))}
            </select>
          </label>
        )}
        {extraFilters.map((k) => (
          <Field
            key={k + filters[k]}
            label={l(k)}
            type={k.endsWith("date") ? "date" : "text"}
            defaultValue={filters[k] || ""}
            pattern={k.endsWith("_id") ? uuid : undefined}
            onBlur={(e) => {
              if (e.target.reportValidity()) update(k, e.target.value);
            }}
          />
        ))}
        {kind === "customers" && (
          <label>
            {l("gender")}
            <select
              value={filters.gender || ""}
              onChange={(e) => update("gender", e.target.value)}
            >
              <option value="">{t("الكل", "All")}</option>
              {["male", "female", "unspecified"].map((k) => (
                <option key={k} value={k}>
                  {l(k)}
                </option>
              ))}
            </select>
          </label>
        )}
        <Button>{t("بحث", "Search")}</Button>
        <Button
          type="button"
          tone="ghost"
          onClick={() => {
            input("");
            submit("");
            set({});
          }}
        >
          {t("مسح", "Clear")}
        </Button>
      </form>
      {list.data ? (
        <Table rows={list.data.results} kind={kind} />
      ) : (
        <div className="record-list__loading" />
      )}
      <header>
        <Button
          tone="secondary"
          disabled={!list.data?.previous}
          onClick={() => update("page", String(page - 1))}
        >
          {t("السابق", "Previous")}
        </Button>
        {page}
        <Button
          tone="secondary"
          disabled={!list.data?.next}
          onClick={() => update("page", String(page + 1))}
        >
          {t("التالي", "Next")}
        </Button>
      </header>
    </section>
  );
}
