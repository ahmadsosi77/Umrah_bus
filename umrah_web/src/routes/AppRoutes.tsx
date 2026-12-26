import { lazy } from "react";
import { Navigate, useLocation, useRoutes, useParams } from "react-router-dom";
import { useSession } from "@/context/Session";
import { useText } from "@/hooks/useText";
import Layout from "@/components/Layout/Layout/Layout";
const Login = lazy(() => import("@/pages/Login/Login"));
const Registration = lazy(() => import("@/pages/Registration/Registration"));
const ForgotPassword = lazy(
  () => import("@/pages/ForgotPassword/ForgotPassword"),
);
const ResetPassword = lazy(() => import("@/pages/ResetPassword/ResetPassword"));
const VerifyEmail = lazy(() => import("@/pages/VerifyEmail/VerifyEmail"));
const ResendVerification = lazy(
  () => import("@/pages/ResendVerification/ResendVerification"),
);
const ChangePassword = lazy(
  () => import("@/pages/ChangePassword/ChangePassword"),
);
const AdminHome = lazy(() => import("@/pages/AdminHome/AdminHome"));
const EmployeeHome = lazy(() => import("@/pages/EmployeeHome/EmployeeHome"));
const Profile = lazy(() => import("@/pages/Profile/Profile"));
const CompanySettings = lazy(
  () => import("@/pages/CompanySettings/CompanySettings"),
);
const Employees = lazy(() => import("@/pages/Employees/Employees"));
const AddEmployee = lazy(() => import("@/pages/AddEmployee/AddEmployee"));
const EditEmployee = lazy(() => import("@/pages/EditEmployee/EditEmployee"));
const EmployeeDetails = lazy(
  () => import("@/pages/EmployeeDetails/EmployeeDetails"),
);
const Agents = lazy(() => import("@/pages/Agents/Agents"));
const MembershipRequests = lazy(
  () => import("@/pages/MembershipRequests/MembershipRequests"),
);
const AgentDetails = lazy(() => import("@/pages/AgentDetails/AgentDetails"));
const Contracts = lazy(() => import("@/pages/Contracts/Contracts"));
const AddContract = lazy(() => import("@/pages/AddContract/AddContract"));
const EditContract = lazy(() => import("@/pages/EditContract/EditContract"));
const ContractDetails = lazy(
  () => import("@/pages/ContractDetails/ContractDetails"),
);
const Customers = lazy(() => import("@/pages/Customers/Customers"));
const AddCustomer = lazy(() => import("@/pages/AddCustomer/AddCustomer"));
const EditCustomer = lazy(() => import("@/pages/EditCustomer/EditCustomer"));
const CustomerDetails = lazy(
  () => import("@/pages/CustomerDetails/CustomerDetails"),
);
const TravelRequests = lazy(
  () => import("@/pages/TravelRequests/TravelRequests"),
);
const TravelRequestDetails = lazy(
  () => import("@/pages/TravelRequestDetails/TravelRequestDetails"),
);
const Passports = lazy(() => import("@/pages/Passports/Passports"));
const PassportDetails = lazy(
  () => import("@/pages/PassportDetails/PassportDetails"),
);
const Preview = import.meta.env.DEV
  ? lazy(() => import("@/pages/Preview/Preview"))
  : null;
function Guard({
  children,
  admin = false,
}: {
  children: React.ReactNode;
  admin?: boolean;
}) {
  const { user } = useSession(),
    { pathname } = useLocation(),
    { id } = useParams(),
    t = useText();
  if (!user)
    return (
      <Navigate
        replace
        to="/login"
        state={{ from: pathname === "/" ? "/dashboard" : pathname }}
      />
    );
  const invalid =
    id && !/^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(id);
  return (
    <Layout user={user}>
      {admin && user.role !== "admin" ? (
        <section>{t("غير مصرح", "Access denied")}</section>
      ) : invalid ? (
        <section>{t("الصفحة غير موجودة", "Page missing")}</section>
      ) : (
        <div className="route-screen" key={pathname}>
          {children}
        </div>
      )}
    </Layout>
  );
}
export default function AppRoutes() {
  const { user } = useSession(),
    t = useText();
  return useRoutes([
    { path: "/", element: <Navigate replace to="/dashboard" /> },
    ...(Preview
      ? ["/dev/template", "/dev/components", "/dev/auth-layout"].map(
          (path) => ({ path, element: <Preview /> }),
        )
      : []),
    {
      path: "/dashboard",
      element: (
        <Guard>
          {user?.role === "admin" ? <AdminHome /> : <EmployeeHome />}
        </Guard>
      ),
    },
    {
      path: "/login",
      element: user ? <Navigate to="/dashboard" /> : <Login />,
    },
    {
      path: "/register",
      element: user ? <Navigate to="/dashboard" /> : <Registration />,
    },
    {
      path: "/forgot-password",
      element: user ? <Navigate to="/dashboard" /> : <ForgotPassword />,
    },
    {
      path: "/reset-password",
      element: user ? <Navigate to="/dashboard" /> : <ResetPassword />,
    },
    {
      path: "/verify-email",
      element: user ? <Navigate to="/dashboard" /> : <VerifyEmail />,
    },
    {
      path: "/resend-verification",
      element: user ? <Navigate to="/dashboard" /> : <ResendVerification />,
    },
    {
      path: "/profile/change-password",
      element: (
        <Guard>
          <ChangePassword />
        </Guard>
      ),
    },
    {
      path: "/profile",
      element: (
        <Guard>
          <Profile />
        </Guard>
      ),
    },
    {
      path: "/settings/company",
      element: (
        <Guard admin>
          <CompanySettings />
        </Guard>
      ),
    },
    {
      path: "/employees",
      element: (
        <Guard admin>
          <Employees />
        </Guard>
      ),
    },
    {
      path: "/employees/new",
      element: (
        <Guard admin>
          <AddEmployee />
        </Guard>
      ),
    },
    {
      path: "/employees/:id/edit",
      element: (
        <Guard admin>
          <EditEmployee />
        </Guard>
      ),
    },
    {
      path: "/employees/:id",
      element: (
        <Guard admin>
          <EmployeeDetails />
        </Guard>
      ),
    },
    {
      path: "/agents",
      element: (
        <Guard admin>
          <Agents />
        </Guard>
      ),
    },
    {
      path: "/agents/membership-requests",
      element: (
        <Guard admin>
          <MembershipRequests />
        </Guard>
      ),
    },
    {
      path: "/agents/:id",
      element: (
        <Guard admin>
          <AgentDetails />
        </Guard>
      ),
    },
    {
      path: "/contracts",
      element: (
        <Guard>
          <Contracts />
        </Guard>
      ),
    },
    {
      path: "/contracts/new",
      element: (
        <Guard admin>
          <AddContract />
        </Guard>
      ),
    },
    {
      path: "/contracts/:id/edit",
      element: (
        <Guard admin>
          <EditContract />
        </Guard>
      ),
    },
    {
      path: "/contracts/:id",
      element: (
        <Guard>
          <ContractDetails />
        </Guard>
      ),
    },
    {
      path: "/customers",
      element: (
        <Guard>
          <Customers />
        </Guard>
      ),
    },
    {
      path: "/customers/new",
      element: (
        <Guard>
          <AddCustomer />
        </Guard>
      ),
    },
    {
      path: "/customers/:id/edit",
      element: (
        <Guard>
          <EditCustomer />
        </Guard>
      ),
    },
    {
      path: "/customers/:id",
      element: (
        <Guard>
          <CustomerDetails />
        </Guard>
      ),
    },
    {
      path: "/travel-requests",
      element: (
        <Guard>
          <TravelRequests />
        </Guard>
      ),
    },
    {
      path: "/travel-requests/:id",
      element: (
        <Guard>
          <TravelRequestDetails />
        </Guard>
      ),
    },
    {
      path: "/passports",
      element: (
        <Guard>
          <Passports />
        </Guard>
      ),
    },
    {
      path: "/passports/:id",
      element: (
        <Guard>
          <PassportDetails />
        </Guard>
      ),
    },
    {
      path: "*",
      element: (
        <Guard>
          <section>{t("الصفحة غير موجودة", "Page missing")}</section>
        </Guard>
      ),
    },
  ]);
}
