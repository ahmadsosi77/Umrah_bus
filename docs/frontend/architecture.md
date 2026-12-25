# Web architecture after WEB 11.5

Start at main.tsx for the global styles, router and query client. App.tsx adds the render error boundary, Suspense and session provider. routes/AppRoutes.tsx maps the public, guarded and development URLs to lazy pages. The same dashboard URL chooses one of two role pages. A guard checks staff access and UUID shape. Navigation visibility comes from routes/navigation.ts. Django enforces object access.

Pages select the screen, resource, editing mode or filter options. Shared list and detail components own repeated query and action logic. Change the allowed form fields and table column sets in utils/records.ts. Add a module-specific component when a resource needs its own interaction. Grouping is by page and component, with no repository layer. The context and route files coordinate rendering and contain no standalone visual widgets.

The API client and query configuration are in api/axios.ts. Account operations, record URLs and writes, and document downloads live in account.ts, records.ts and passports.ts. hooks/useData.ts passes the query abort signal to Axios. types/models.ts defines User, Row and Page. Row still allows server-specific fields. See [routes](routes.md) and [API contracts](api-integration.md).

## Complete source tree

```text
src/
  api/
    account.ts
    axios.ts
    passports.ts
    records.ts
  App.css
  App.tsx
  assets/
    backgrounds/
      makkah-landscape.webp
  components/
    Auth/
      AccountForm/
        AccountForm.css
        AccountForm.tsx
    Customers/
      CustomerPassports/
        CustomerPassports.css
        CustomerPassports.tsx
    Dashboard/
      Dashboard/
        Dashboard.css
        Dashboard.tsx
      Summary/
        Summary.css
        Summary.tsx
      Tile/
        Tile.css
        Tile.tsx
    Layout/
      AppBackground/
        AppBackground.css
        AppBackground.tsx
      AuthLayout/
        AuthLayout.css
        AuthLayout.tsx
      Brand/
        Brand.css
        Brand.tsx
      Language/
        Language.css
        Language.tsx
      Layout/
        Layout.css
        Layout.tsx
      Navbar/
        Navbar.css
        Navbar.tsx
      Sidebar/
        Sidebar.css
        Sidebar.tsx
    Passports/
      Documents/
        Documents.css
        Documents.tsx
      ImagePanel/
        ImagePanel.css
        ImagePanel.tsx
    Shared/
      Button/
        Button.css
        Button.tsx
      ContractTitle/
        ContractTitle.css
        ContractTitle.tsx
      CustomerName/
        CustomerName.css
        CustomerName.tsx
      Field/
        Field.css
        Field.tsx
      Modal/
        Modal.css
        Modal.tsx
      RecordDetails/
        RecordDetails.css
        RecordDetails.tsx
      RecordFields/
        RecordFields.css
        RecordFields.tsx
      RecordList/
        RecordList.css
        RecordList.tsx
      Table/
        Table.css
        Table.tsx
      Value/
        Value.css
        Value.tsx
  context/
    Session.tsx
  hooks/
    useData.ts
    useText.ts
  locales/
    i18n.ts
    labels.ts
  main.tsx
  pages/
    AddContract/
      AddContract.css
      AddContract.tsx
    AddCustomer/
      AddCustomer.css
      AddCustomer.tsx
    AddEmployee/
      AddEmployee.css
      AddEmployee.tsx
    AdminHome/
      AdminHome.css
      AdminHome.tsx
    AgentDetails/
      AgentDetails.css
      AgentDetails.tsx
    Agents/
      Agents.css
      Agents.tsx
    ChangePassword/
      ChangePassword.css
      ChangePassword.tsx
    CompanySettings/
      CompanySettings.css
      CompanySettings.tsx
    ContractDetails/
      ContractDetails.css
      ContractDetails.tsx
    Contracts/
      Contracts.css
      Contracts.tsx
    CustomerDetails/
      CustomerDetails.css
      CustomerDetails.tsx
    Customers/
      Customers.css
      Customers.tsx
    EditContract/
      EditContract.css
      EditContract.tsx
    EditCustomer/
      EditCustomer.css
      EditCustomer.tsx
    EditEmployee/
      EditEmployee.css
      EditEmployee.tsx
    EmployeeDetails/
      EmployeeDetails.css
      EmployeeDetails.tsx
    EmployeeHome/
      EmployeeHome.css
      EmployeeHome.tsx
    Employees/
      Employees.css
      Employees.tsx
    ForgotPassword/
      ForgotPassword.css
      ForgotPassword.tsx
    Login/
      Login.css
      Login.tsx
    MembershipRequests/
      MembershipRequests.css
      MembershipRequests.tsx
    PassportDetails/
      PassportDetails.css
      PassportDetails.tsx
    Passports/
      Passports.css
      Passports.tsx
    Preview/
      Preview.css
      Preview.tsx
    Profile/
      Profile.css
      Profile.tsx
    ResendVerification/
      ResendVerification.css
      ResendVerification.tsx
    ResetPassword/
      ResetPassword.css
      ResetPassword.tsx
    TravelRequestDetails/
      TravelRequestDetails.css
      TravelRequestDetails.tsx
    TravelRequests/
      TravelRequests.css
      TravelRequests.tsx
    VerifyEmail/
      VerifyEmail.css
      VerifyEmail.tsx
  routes/
    AppRoutes.tsx
    navigation.ts
  styles/
    colors.css
    global.css
    typography.css
    variables.css
  types/
    models.ts
  utils/
    records.ts
```

The frontend root also contains AGENTS.md, README.md, .env.example, .gitignore, components.json, eslint.config.js, index.html, package.json, package-lock.json, tsconfig.json and vite.config.ts. Generated dependencies and build output are excluded.

## Locked direct versions

### dependencies
- @fontsource-variable/inter 6.0.0
- @fontsource/ibm-plex-sans-arabic 6.0.0
- @hookform/resolvers 7.0.29
- @tanstack/react-query 5.108.9
- @tanstack/react-table 8.21.3
- axios 1.23.0
- i18next 27.2.17
- lucide-react 1.96.0
- radix-ui 1.9.1
- react 19.3.1
- react-dom 19.3.1
- react-hook-form 7.94.0
- react-i18next 18.0.5
- react-router-dom 7.18.8
- sonner 2.0.8
- zod 4.6.7
### devDependencies
- @eslint/js 10.0.1
- @types/react 19.3.4
- @types/react-dom 19.3.0
- eslint 10.17.0
- prettier 3.10.3
- typescript 6.0.3
- typescript-eslint 8.77.0
- vite 8.4.6
