import { useState } from "react";
import { Link } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { AuthLayout } from "@/components/Layout/AuthLayout/AuthLayout";
import { Field } from "@/components/Shared/Field/Field";
import { Button } from "@/components/Shared/Button/Button";
import { submitAccount } from "@/api/account";
import { message } from "@/api/axios";
import { useText } from "@/hooks/useText";
import animation from "@/assets/umrah-animated.svg";
import "./Registration.css";

const schema = z
  .object({
    name: z.string().trim().min(1),
    full_name: z.string().trim().min(1),
    email: z.string().trim().email(),
    phone: z.string().trim().min(1),
    password: z.string().min(1),
    password_confirm: z.string().min(1),
  });

type RegistrationValues = z.infer<typeof schema>;

export default function Registration() {
  const t = useText();
  const [error, setError] = useState("");
  const [complete, setComplete] = useState(false);
  const {
    register,
    handleSubmit,
    formState: { isSubmitting },
  } = useForm<RegistrationValues>({ resolver: zodResolver(schema) });

  return (
    <AuthLayout>
      <section className="registration">
        <img className="registration__mark" src={animation} alt="" aria-hidden="true" />
        <h1>{t("إنشاء حساب وكيل", "Create an agent account")}</h1>
        {complete ? (
          <p className="registration__success" role="status">
            {t(
              "تم إنشاء الحساب. تحقق من بريدك الإلكتروني لتفعيل الحساب.",
              "Your account is ready. Check your email to verify it.",
            )}
          </p>
        ) : (
          <form
            className="account-form registration__form"
            onSubmit={handleSubmit(async (values) => {
              setError("");
              if (values.password !== values.password_confirm) {
                setError(t("كلمتا المرور غير متطابقتين", "Passwords do not match"));
                return;
              }
              try {
                await submitAccount("register", values);
                setComplete(true);
              } catch (e) {
                setError(message(e));
              }
            })}
          >
            <Field
              {...register("name")}
              label={t("اسم المستخدم", "Username")}
              autoComplete="username"
              required
            />
            <Field
              {...register("full_name")}
              label={t("الاسم الكامل", "Full name")}
              autoComplete="name"
              required
            />
            <Field
              {...register("email")}
              label={t("البريد الإلكتروني", "Email")}
              type="email"
              autoComplete="email"
              required
            />
            <Field
              {...register("phone")}
              label={t("رقم الهاتف", "Phone number")}
              type="tel"
              autoComplete="tel"
              required
            />
            <Field
              {...register("password")}
              label={t("كلمة المرور", "Password")}
              type="password"
              autoComplete="new-password"
              required
            />
            <Field
              {...register("password_confirm")}
              label={t("تأكيد كلمة المرور", "Confirm password")}
              type="password"
              autoComplete="new-password"
              required
            />
            {error && <div role="alert">{error}</div>}
            <Button loading={isSubmitting}>
              {t("إنشاء الحساب", "Create account")}
            </Button>
          </form>
        )}
        <div className="registration__login">
          <Link to="/login">
            {t("لديك حساب؟ تسجيل الدخول", "Already registered? Sign in")}
          </Link>
        </div>
      </section>
    </AuthLayout>
  );
}
