import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useText, type Page, message } from "./core";
import { fields, url, useData, useLabel, type Row } from "./data";
import Table from "./Table";
import { Button, Field } from "./ui";
import Details from "./Details";
export default function Records({
  kind,
  id,
  edit,
  admin,
  refresh,
}: {
  kind: string;
  id?: string;
  edit: boolean;
  admin: boolean;
  refresh: () => void;
}) {
  const t = useText(),
    l = useLabel(),
    [params, set] = useSearchParams(),
    pending = id === "membership-requests",
    single = ["settings", "profile"].includes(kind);
  const detail = single || (!!id && !pending),
    creating = id === "new",
    path = url(kind) + (detail && !single && !creating ? id + "/" : "");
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
    "contract_id",
  ])
    if (params.get(k)) filters[k] = params.get(k)!;
  const uuid = "[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}";
  for (const key of ["agent_id", "contract_id", "customer_id"])
    if (!new RegExp("^" + uuid + "$").test(filters[key])) delete filters[key];
  if (submitted)
    filters[kind === "passports" ? "customer_id" : "search"] = submitted;
  if (pending) filters.status = "pending";
  const list = useData<Page<Row>>(path, filters, !detail),
    record = useData<Row>(path, {}, detail && !creating),
    q = detail ? record : list;
  const page = Number(filters.page || 1),
    [search, type] =
      kind === "passports" ? ["customer_id", "text"] : ["search", "search"];
  const [term, input] = useState(filters[search] || "");
  function update(k: string, v: string) {
    const next = new URLSearchParams(params);
    next.delete("page");
    if (k === "page" && !v) next.delete("customer_id");
    if (v) next.set(k, v);
    else next.delete(k);
    set(next);
  }
  const choices: Record<string, string[]> = {
    agents: ["pending", "approved", "rejected", "suspended"],
    "travel-requests": ["draft", "submitted"],
    employees: ["true", "false"],
    customers: ["true", "false"],
    contracts: ["true", "false"],
  };
  const filter = choices[kind]?.[0] === "true" ? "is_active" : "status";
  const mutable =
    !!fields[kind] && (admin || kind === "customers" || kind === "profile");
  if (!creating && q.error)
    return (
      <section role="alert">
        {!detail && (
          <Button
            onClick={() => {
              input("");
              submit("");
              set({});
            }}
          >
            {t("مسح", "Clear")}
          </Button>
        )}{" "}
        {message(q.error)}{" "}
        <Button onClick={() => q.refetch()}>
          {t("إعادة المحاولة", "Retry")}
        </Button>
      </section>
    );
  if (detail)
    return creating || record.data ? (
      <Details
        {...{ kind, path, refresh, mutable }}
        row={record.data || { id: "" }}
        editing={edit || creating}
      />
    ) : (
      <section>…</section>
    );
  return (
    <section className="stack">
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
      <form
        className="!flex items-end flex-wrap"
        onSubmit={(e) => {
          e.preventDefault();
          submit(term);
          update("page", "");
        }}
      >
        <Field
          type={type}
          pattern={kind === "passports" ? uuid : undefined}
          label={search === "search" ? t("بحث", "Search") : l(search)}
          value={term}
          onChange={(e) => input(e.target.value)}
        />
        {!pending && choices[kind] && (
          <label>
            {l(filter)}
            <select
              value={filters[filter] || ""}
              onChange={(e) => update(filter, e.target.value)}
            >
              <option value="">{t("الكل", "All")}</option>
              {choices[kind].map((v) => (
                <option key={v} value={v}>
                  {l(v)}
                </option>
              ))}
            </select>
          </label>
        )}
        {(kind === "travel-requests"
          ? ["departure_date", "return_date", "agent_id", "contract_id"]
          : kind === "contracts"
            ? ["departure_date", "return_date"]
            : []
        ).map((k) => (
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
        <div className="animate-pulse bg-ivory h-32" />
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
