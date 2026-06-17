# STORIES.md
**Project:** content‑shield  
**Product Type:** SaaS – Automated Copyright Clearance & Licensing  
**Target Users:** Developers, Startup Founders, Content Managers, Legal Teams, Platform Operators  

---  

## Epic 1 – Account & Billing Management  
*Enable users to securely create, manage, and pay for their content‑shield subscriptions.*

| # | User Story | Acceptance Criteria |
|---|------------|----------------------|
| 1 | **As a prospective user, I want to sign‑up with email or SSO, so that I can start a free trial without friction.** | • Sign‑up page offers email/password and OAuth (Google, GitHub). <br>• Email verification link is sent and must be confirmed before trial activation.<br>• Trial period (14 days) is automatically applied and displayed in the dashboard. |
| 2 | **As a paying customer, I want to add and update my payment method, so that my subscription can be billed automatically.** | • Integration with Stripe (or equivalent) for card storage.<br>• UI to add, edit, or remove payment methods.<br>• Billing events (successful, failed, upcoming) trigger email notifications. |
| 3 | **As an account admin, I want to view usage‑based invoices, so that I can reconcile costs with my team.** | • Invoice list shows date, period, amount, and line‑items (e.g., “10 k API calls”).<br>• PDF download button for each invoice.<br>• Invoice data is exportable as CSV. |

## Epic 2 – Content Ingestion & Classification  
*Allow users to submit content and have it automatically identified for copyright status.*

| # | User Story | Acceptance Criteria |
|---|------------|----------------------|
| 4 | **As a developer, I want a REST API endpoint to upload a file or URL, so that I can programmatically request clearance.** | • `POST /v1/ingest` accepts multipart file or JSON `{url: "…"}`.<br>• Returns a unique `job_id` and immediate status `queued`.<br>• Supports common media types (image, video, audio, text, PDF). |
| 5 | **As a content manager, I want the system to classify the uploaded asset (e.g., “public domain”, “licensed”, “unknown”), so that I know the next steps.** | • Classification runs within 30 seconds for ≤5 MB assets.<br>• Results include a confidence score and a short rationale.<br>• Classification categories: `PUBLIC_DOMAIN`, `LICENSED`, `COPYRIGHTED`, `UNKNOWN`. |
| 6 | **As a legal reviewer, I want to see a visual preview of the asset alongside its classification, so that I can manually verify edge cases.** | • Dashboard view shows thumbnail/video preview + metadata.<br>• Clicking a result opens a modal with full‑size preview and raw detection data. |

## Epic 3 – Automated Licensing & Clearance Workflow  
*Generate licensing options or clearance decisions based on classification.*

| # | User Story | Acceptance Criteria |
|---|------------|----------------------|
| 7 | **As a startup founder, I want the platform to suggest a ready‑to‑use license (e.g., Creative Commons, royalty‑free), so that I can quickly comply.** | • For `PUBLIC_DOMAIN` → suggest “No license needed”.<br>• For `COPYRIGHTED` → present purchasable licenses from partner catalog.<br>• License suggestion includes price, terms, and a “Apply License” button. |
| 8 | **As a developer, I want to programmatically retrieve a signed license document, so that I can embed it in my product build pipeline.** | • `GET /v1/license/{job_id}` returns a PDF/JSON license with digital signature.<br>• Response includes `license_id`, `valid_until`, and a SHA‑256 hash of the original content. |
| 9 | **As a compliance officer, I want an audit log of all clearance actions, so that I can demonstrate due diligence during legal reviews.** | • Immutable log stored in append‑only datastore.<br>• Each entry records user, timestamp, asset hash, classification, chosen license, and outcome.<br>• Log can be exported via `GET /v1/audit?job_id=…`. |

## Epic 4 – Monitoring, Alerts & Reporting  
*Provide visibility into usage, risk, and system health.*

| # | User Story | Acceptance Criteria |
|---|------------|----------------------|
|10| **As a platform operator, I want real‑time metrics (requests/sec, error rate, latency), so that I can ensure SLA compliance.**| • Metrics exposed via Prometheus endpoint `/metrics`.<br>• Dashboard charts for the last 24 h, 7 d, 30 d.<br>• Alerts fire on >2 % error rate or latency >2 s for >5 min. |
|11| **As a product manager, I want a monthly usage report per account, so that I can identify upsell opportunities.**| • Report includes total assets processed, breakdown by type, and spend per license.<br>• Delivered by email on the first day of each month and viewable in the UI. |
|12| **As a security auditor, I want all data‑in‑transit to be encrypted and stored assets to be encrypted at rest, so that we meet GDPR/CCPA requirements.**| • TLS 1.3 enforced for all endpoints.<br>• Assets stored in encrypted S3 bucket (AES‑256) with bucket‑level IAM policies.<br>• Encryption keys rotated quarterly. |

## Epic 5 – Integration & Extensibility (MVP Stretch)  
*Enable third‑party platforms to embed content‑shield capabilities.*

| # | User Story | Acceptance Criteria |
|---|------------|----------------------|
|13| **As a SaaS marketplace partner, I want a webhook that notifies me when clearance is complete, so I can automatically publish the asset.**| • Configurable webhook URL per account.<br>• Payload includes `job_id`, `status`, `license_url`.<br>• Retries with exponential back‑off up to 5 attempts. |
|14| **As an open‑source community contributor, I want a CLI tool to interact with content‑shield, so that I can use it in CI pipelines.**| • `cshield upload <path|url>` returns `job_id` and final status.<br>• Supports JSON output flag for machine parsing.<br>• Distributed via npm and pip. |
|15| **As an enterprise admin, I want role‑based access control (RBAC), so that only authorized team members can approve licenses.**| • Roles: `Owner`, `Admin`, `Reviewer`, `Viewer`.<br>• Permissions matrix documented and enforced on API endpoints.<br>• UI for assigning roles to team members. |

---  

### Prioritisation for MVP  
1. **Epic 1** – Account & Billing (Stories 1‑3)  
2. **Epic 2** – Ingestion & Classification (Stories 4‑6)  
3. **Epic 3** – Licensing Workflow (Stories 7‑9)  

*Epics 4 and 5 are slated for post‑MVP releases but are defined now to guide architecture and future sprints.*
