import { useState } from "react";
import { Field, Button } from "./ui";
import { Link } from "react-router-dom";
import { useText, type Page, type User } from "./core";
import { nav } from "./navigation";
import { useData, url, type Row } from "./data";
import Table from "./Table";
function Tile({
  index,
  pending = false,
}: {
  index: number;
  pending?: boolean;
}) {
  const [k, a, e, Icon] = nav[index],
    t = useText(),
    q = useData<Page<Row>>(
      url(k),
      pending
        ? { status: "pending" }
        : k === "agents"
          ? { status: "approved" }
          : k === "employees"
            ? { is_active: "true" }
            : {},
    );
  return (
    <Link to={"/" + k + (pending ? "/membership-requests" : "")}>
      <section>
        <header>
          <Icon />
          <b>{q.data?.count ?? (q.isError ? "—" : "…")}</b>
        </header>
        {pending
          ? t("طلبات الانضمام", "Pending requests")
          : k === "employees"
            ? t("الموظفون النشطون", "Active employees")
            : t(a, e)}
      </section>
    </Link>
  );
}
export default function Dashboard({ user }: { user: User }) {
  const t = useText(),
    [search, submit] = useState(""),
    admin = user.role === "admin",
    q = useData<Page<Row>>(
      "travel-requests/",
      admin ? {} : { status: "submitted", search },
    );
  return (
    <div className="stack">
      <div className="hero">
        <p>
          {new Date().toLocaleDateString(document.documentElement.lang, {
            dateStyle: "full",
            timeZone: "Asia/Damascus",
          })}
        </p>
        <h1>
          {t("أهلاً بك، ", "Welcome, ")}
          {user.full_name}
        </h1>
        <div>{user.company_relationship?.company?.name}</div>
      </div>
      <div className="gridcards">
        {(admin ? [1, 2, 6, 5, 4] : [1, 2, 3, 4]).map((i) => (
          <Tile key={i} index={i} />
        ))}
        {admin && <Tile index={5} pending />}
      </div>
      <section className="stack">
        <header>
          <h2>{t("أحدث طلبات العمرة", "Recent requests")}</h2>
          <div className="row">
            {admin && (
              <>
                <Link className="btn secondary" to="/employees/new">
                  {t("إضافة موظف", "Add employee")}
                </Link>
                <Link className="btn primary" to="/contracts/new">
                  {t("إضافة عقد", "Add contract")}
                </Link>
              </>
            )}
            <Link to="/travel-requests">
              {t("عرض الطلبات", "View requests")}
            </Link>
          </div>
        </header>
        {!admin && (
          <form
            className="!flex items-end flex-wrap"
            onSubmit={(e) => {
              e.preventDefault();
              submit(
                String(
                  new FormData(e.currentTarget).get("number") || "",
                ).trim(),
              );
            }}
          >
            <Field
              name="number"
              type="search"
              label={t("رقم الطلب", "Request number")}
            />
            <Button>{t("بحث", "Search")}</Button>
            <Link to="/customers">{t("البحث عن معتمر", "Find traveler")}</Link>
          </form>
        )}
        {q.data ? (
          <Table rows={q.data.results.slice(0, 5)} kind="travel-requests" />
        ) : (
          <button onClick={() => q.refetch()}>
            {q.isError ? t("إعادة المحاولة", "Retry") : "…"}
          </button>
        )}
      </section>
      {admin && (
        <>
          <Summary kind="agents" />
          <Summary kind="contracts" />
        </>
      )}
    </div>
  );
}
function Summary({ kind }: { kind: "agents" | "contracts" }) {
  const t = useText(),
    agents = kind === "agents",
    q = useData<Page<Row>>(url(kind), agents ? { status: "pending" } : {});
  return (
    <section className="stack">
      <header>
        <h2>
          {agents
            ? t("طلبات الانضمام", "Membership requests")
            : t("العقود", "Contracts")}
        </h2>
        <Link to={agents ? "/agents/membership-requests" : "/contracts"}>
          {t("عرض الكل", "View all")}
        </Link>
      </header>
      {q.data ? (
        <Table rows={q.data.results.slice(0, 3)} kind={kind} />
      ) : q.isError ? (
        <Button onClick={() => q.refetch()}>
          {t("إعادة المحاولة", "Retry")}
        </Button>
      ) : (
        "…"
      )}
    </section>
  );
}
