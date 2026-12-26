import { Button } from "@/components/Shared/Button/Button";
import { AuthLayout } from "@/components/Layout/AuthLayout/AuthLayout";
import { Field } from "@/components/Shared/Field/Field";
import { useState, useEffect } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useSession } from "@/context/Session";
import { useText } from "@/hooks/useText";
import { currentUser, submitAccount } from "@/api/account";
import { session, message } from "@/api/axios";

import "./AccountForm.css";
export default function AccountForm({
  page,
  className,
}: {
  page: string;
  className: string;
}) {
  const { login } = useSession();
  const { pathname, search, state } = useLocation(),
    go = useNavigate(),
    t = useText();
  const sign = page === "login",
    change = page === "change-password",
    verify = page === "verify-email",
    forgot = page === "forgot-password" || page === "resend-verification";
  const [params] = useState(() => new URLSearchParams(search)),
    [error, set] = useState(""),
    [done, finish] = useState(false);
  const title = sign
    ? t("تسجيل الدخول", "Sign in")
    : change
      ? t("تغيير كلمة المرور", "Change password")
      : verify
        ? t("تأكيد البريد الإلكتروني", "Verify email")
        : forgot
          ? page === "resend-verification"
            ? t("إعادة إرسال رابط التفعيل", "Resend verification")
            : t("استعادة كلمة المرور", "Recover password")
          : t("تعيين كلمة المرور", "Reset password");
  const fields = sign
    ? ["name", "password"]
    : forgot
      ? ["email"]
      : verify
        ? []
        : [
            ...(change ? ["current_password"] : []),
            "new_password",
            "password_confirm",
          ];
  const labels: Record<string, string> = {
    name: t("اسم المستخدم", "Username"),
    password: t("كلمة المرور", "Password"),
    email: t("البريد الإلكتروني", "Email"),
    current_password: t("كلمة المرور الحالية", "Current password"),
    new_password: t("كلمة المرور الجديدة", "New password"),
    password_confirm: t("تأكيد كلمة المرور", "Confirm password"),
  };
  const {
    register,
    handleSubmit,
    formState: { isSubmitting },
  } = useForm({ resolver: zodResolver(z.record(z.string(), z.string())) });
  useEffect(() => {
    if (search) history.replaceState(history.state, "", pathname);
  }, [pathname, search]);
  const invalid =
    (verify || page === "reset-password") &&
    (!params.get("uid") || !params.get("token"));
  const panel = (
    <>
      <h1>{title}</h1>
      {invalid ? (
        <p>{t("الرابط غير صالح", "Invalid link")}</p>
      ) : done ? (
        <p role="status">
          {forgot
            ? t(
                "إذا كان الحساب متاحاً ستصلك رسالة بالبريد الإلكتروني",
                "If eligible, you will receive an email",
              )
            : t("تمت العملية بنجاح", "Completed successfully")}
        </p>
      ) : (
        <form
          className="account-form"
          onSubmit={handleSubmit(async (data) => {
            set("");
            if (
              data.new_password &&
              data.new_password !== data.password_confirm
            )
              return set(t("كلمتا المرور غير متطابقتين", "Passwords differ"));
            try {
              const r = await submitAccount(
                page,
                verify || page === "reset-password"
                  ? {
                      ...data,
                      uid: params.get("uid"),
                      token: params.get("token"),
                    }
                  : data,
              );
              if (sign) {
                session(r.data);
                const u = await currentUser();
                if (
                  !u.is_active ||
                  !["admin", "user"].includes(u.role) ||
                  !u.company_relationship?.company
                ) {
                  session();
                  return set(
                    t(
                      "يتطلب الدخول حساباً مرتبطاً بشركة",
                      "A company staff account is required",
                    ),
                  );
                }
                sessionStorage.setItem("bus-user", u.id);
                login(u);
                go(state?.from || "/dashboard", { replace: true });
              } else if (change) {
                session();
                login(null);
                toast.success(t("سجل الدخول من جديد", "Sign in again"));
                go("/login");
              } else finish(true);
            } catch (e) {
              if (sign) session();
              set(
                sign
                  ? t(
                      "تعذّر الدخول. تحقق من بياناتك وتفعيل الحساب",
                      "Check your credentials and account activation",
                    )
                  : message(e),
              );
            }
          })}
        >
          {fields.map((f) => (
            <Field
              key={f}
              {...register(f)}
              label={labels[f]}
              required
              type={
                f === "name" ? "text" : f === "email" ? "email" : "password"
              }
              autoComplete={
                f === "name"
                  ? "username"
                  : f.startsWith("new")
                    ? "new-password"
                    : "off"
              }
            />
          ))}
          {error && <div role="alert">{error}</div>}
          <Button loading={isSubmitting}>{title}</Button>
        </form>
      )}
      {!change && (
        <div className="account-form__links">
          <Link to={sign ? "/forgot-password" : "/login"}>
            {sign
              ? t("نسيت كلمة المرور؟", "Forgot password?")
              : t("العودة لتسجيل الدخول", "Back to login")}
          </Link>
          {(verify || sign) && (
            <Link to="/resend-verification">
              {t("إعادة التفعيل", "Resend verification")}
            </Link>
          )}
          {sign && (
            <Link to="/register">
              {t("إنشاء حساب وكيل", "Create an agent account")}
            </Link>
          )}
        </div>
      )}
    </>
  );
  return change ? (
    <section className={className}>{panel}</section>
  ) : (
    <AuthLayout>
      <div className={className}>{panel}</div>
    </AuthLayout>
  );
}
