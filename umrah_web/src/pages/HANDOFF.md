# Pages folder handoff

Location: umrah_web/src/pages/

Route-level screens; each child page has its own TSX and CSS.

## Files in this folder

- No direct source files. This folder groups child folders; read their HANDOFF.md notes.

## Child folders

- AddContract/ — see AddContract/HANDOFF.md
- AddCustomer/ — see AddCustomer/HANDOFF.md
- AddEmployee/ — see AddEmployee/HANDOFF.md
- AdminHome/ — see AdminHome/HANDOFF.md
- AgentDetails/ — see AgentDetails/HANDOFF.md
- Agents/ — see Agents/HANDOFF.md
- ChangePassword/ — see ChangePassword/HANDOFF.md
- CompanySettings/ — see CompanySettings/HANDOFF.md
- ContractDetails/ — see ContractDetails/HANDOFF.md
- Contracts/ — see Contracts/HANDOFF.md
- CustomerDetails/ — see CustomerDetails/HANDOFF.md
- Customers/ — see Customers/HANDOFF.md
- EditContract/ — see EditContract/HANDOFF.md
- EditCustomer/ — see EditCustomer/HANDOFF.md
- EditEmployee/ — see EditEmployee/HANDOFF.md
- EmployeeDetails/ — see EmployeeDetails/HANDOFF.md
- EmployeeHome/ — see EmployeeHome/HANDOFF.md
- Employees/ — see Employees/HANDOFF.md
- ForgotPassword/ — see ForgotPassword/HANDOFF.md
- Login/ — see Login/HANDOFF.md
- MembershipRequests/ — see MembershipRequests/HANDOFF.md
- PassportDetails/ — see PassportDetails/HANDOFF.md
- Passports/ — see Passports/HANDOFF.md
- Preview/ — see Preview/HANDOFF.md
- Profile/ — see Profile/HANDOFF.md
- Registration/ — see Registration/HANDOFF.md
- ResendVerification/ — see ResendVerification/HANDOFF.md
- ResetPassword/ — see ResetPassword/HANDOFF.md
- TravelRequestDetails/ — see TravelRequestDetails/HANDOFF.md
- TravelRequests/ — see TravelRequests/HANDOFF.md
- VerifyEmail/ — see VerifyEmail/HANDOFF.md

## Following a frontend feature

Start at the route or page, then follow its components and hooks into src/api/ and src/types/. Keep custom UI and regular CSS together. Django remains authoritative for access control.
