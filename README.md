# BPMN Process Mapping & Token Simulation Tool

## Overview  
This project is a **process mapping and monitoring tool** inspired by BPMN 2.0 standards.  
It allows organisations to:
- Build and visualise process maps (with inspiration from MS Visio).  
- Upload Visio-exported PDFs or files for conversion.  
- Run token-based simulations to analyse cycle times, bottlenecks, and deficiencies.  
- Gain smart recommendations to improve process efficiency.  

Our goal is to provide a **secure, multi-tenant platform** that organisations can use daily for continuous process monitoring, at a fraction of the cost of competitors.

---

## Key Features  
- **User & Org Management**  
  - Multi-tenant login (Org-based).  
  - Super Admin access for platform oversight.  
  - Secure authentication using Org emails/usernames.  

- **Process Mapping**  
  - Create BPMN 2.0 compliant maps manually or by describing steps.  
  - Upload Visio files or PDFs to auto-generate process flows.  
  - Automated error handling for BPMN compliance.  

- **Token Simulation**  
  - Tokens run through mapped processes from start to end.  
  - Each task can include attributes:  
    - Steps  
    - Systems used  
    - Manual vs. system tasks  
    - Integration points  
    - Time taken  
    - Resolution paths for blockages  
  - Tokens reveal bottlenecks and inefficiencies.  

- **Insights & Exports**  
  - Smart recommendations for process and system improvements.  
  - Export in multiple formats.  
  - Adaptable for multiple organisations.  
  - Reporting by week, fortnight, month, quarter, etc.  

---

## Architecture (High Level)  
- **Frontend**: React + Tailwind + BPMN.js for rendering process diagrams.  
- **Backend**: Node.js (Express) or Python (FastAPI).  
- **Database**: PostgreSQL (multi-tenant design).  
- **Authentication**: Org-based login with Super Admin override.  
- **Simulation Engine**: Custom token-flow engine with cycle time analytics.  
- **Deployment**: Docker containers, deployable to cloud (AWS/Azure/GCP).  

---

## Branching Strategy  
- `main` → Stable release branch.  
- `auth-user-mgmt` → Authentication & user management.  
- `bpmn-core` → BPMN process mapping & validation.  
- `token-simulation` → Token flow engine & analytics.  
- `dashboard-ui` → Dashboard & reporting features.  
- `exports-reports` → Export functionality (PDF, CSV, JSON).  
- `integration-apis` → Future integration connectors.  

---

## Security & Privacy  
- Secure user authentication tied to Org email.  
- Role-based access control (Org Admin, User, Super Admin).  
- Data encryption in transit (TLS) and at rest.  
- Strict separation of Org data (multi-tenant design).  
- Compliance-ready for institutional clients (like universities & government).  

---

## Roadmap  
- ✅ Initial repo setup.  
- 🚧 Build authentication & user management.  
- 🚧 Implement BPMN mapping features.  
- 🚧 Add token simulation engine.  
- 🚧 Insights, exports, and reporting.  
- 🚧 Security & compliance hardening.  

---

## License  
Proprietary – © PYV Solutions Pty Ltd.  
Not for external distribution without permission.  
