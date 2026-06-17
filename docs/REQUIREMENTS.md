# REQUIREMENTS.md  

## 1. Overview  
**Product:** *content‑shield* – a SaaS platform that automatically analyses user‑provided digital content (text, images, audio, video, code snippets, etc.) to determine copyright status, generate clearance reports, and facilitate licensing where required. The service must integrate seamlessly with developer tools, CI/CD pipelines, and web applications, delivering fast, accurate, and legally sound results while minimizing exposure to infringement risk.

---

## 2. Functional Requirements  

| ID | Description | Acceptance Criteria |
|----|-------------|----------------------|
| **FR‑1** | **User Registration & Authentication** | Users can sign‑up with email/password or SSO (OAuth2 – Google, GitHub, Azure AD). MFA optional. Successful registration returns a JWT access token valid for 1 hour and a refresh token. |
| **FR‑2** | **Project & API Key Management** | Authenticated users can create “projects”. Each project generates a unique API key/secret pair used for programmatic access. API keys can be rotated, revoked, or scoped (read‑only, full). |
| **FR‑3** | **Content Ingestion API** | `POST /v1/content` accepts multipart/form‑data or JSON payloads containing: <br>• Text (UTF‑8) <br>• Images (PNG/JPEG/WebP) <br>• Audio (MP3/WAV) <br>• Video (MP4/MKV) <br>• Source code files (any language) <br>Maximum size per request: 100 MB. Returns a `content_id` and immediate status (`queued`). |
| **FR‑4** | **Asynchronous Processing & Callback** | After ingestion, the system queues the content for analysis. Users can provide a webhook URL (`callback_url`) to receive a POST with the final report once ready. If no callback, users poll `GET /v1/content/{content_id}`. |
| **FR‑5** | **Copyright Determination Engine** | For each content type, the engine must: <br>• Text: run similarity search against public domain, Creative Commons, and known copyrighted corpora. <br>• Images/Audio/Video: compute perceptual hashes and compare against licensed databases (e.g., Getty, Shutterstock, Open Images). <br>• Code: query known open‑source licenses (SPDX) and detect copy‑pasted snippets. <br>Results are classified as **Clear**, **Potentially Restricted**, or **Restricted**. |
| **FR‑6** | **Report Generation** | A PDF/HTML report is generated containing: <br>• Content summary (type, size, hash). <br>• Copyright status per segment (e.g., paragraph, frame). <br>• Source references for matches. <br>• Recommended licensing actions (e.g., obtain license, attribute, remove). <br>Report URL is returned in the callback or poll response. |
| **FR‑7** | **Licensing Marketplace Integration** | For items classified as **Restricted**, the platform can (optionally) surface a “Buy License” button linking to partner marketplaces (e.g., Getty, AudioJungle). The system must store transaction IDs and attach them to the report. |
| **FR‑8** | **Audit Log** | Every request, analysis step, and user action is logged with timestamp, user ID, project ID, and outcome. Logs are queryable via `GET /v1/audit?project={id}&from={date}&to={date}` (admin only). |
| **FR‑9** | **Billing & Quota Management** | Each project has a monthly quota (e.g., 10 GB processed, 5 000 analyses). Exceeding quota returns HTTP 429 with a “quota exceeded” error. Billing endpoints allow plan upgrades, usage retrieval, and invoice download. |
| **FR‑10** | **Admin Dashboard** | Internal admin UI provides: <br>• User & project overview <br>• System health metrics <br>• Ability to suspend/revoke accounts <br>• Manual re‑analysis trigger |
| **FR‑11** | **Compliance Export** | Users can export all reports for a given period in a ZIP archive, preserving original content hashes for audit purposes. |
| **FR‑12** | **Versioned API** | All public endpoints are versioned (`/v1/…`). Future breaking changes must be introduced under a new version prefix. |

---

## 3. Non‑Functional Requirements  

| ID | Category | Requirement |
|----|----------|-------------|
| **NFR‑1** | **Performance** | • End‑to‑end latency (ingest → report) ≤ 30 seconds for text ≤ 5 KB, ≤ 60 seconds for media ≤ 50 MB under normal load (≤ 200 concurrent analyses). <br>• System must scale horizontally to handle peak of 5 000 requests/minute. |
| **NFR‑2** | **Scalability** | Deploy as containerised micro‑services (Kubernetes). Stateless front‑end & API layers; stateful services (analysis workers, DB) must support auto‑scaling. |
| **NFR‑3** | **Reliability & Availability** | • 99.9 % uptime SLA (excluding scheduled maintenance). <br>• All API calls must be idempotent; retries safe. <br>• Data loss tolerance < 0.01 % (use replicated storage). |
| **NFR‑4** | **Security** | • All traffic TLS 1.3. <br>• JWT signed with RS256; secret rotation supported. <br>• API keys stored hashed (HMAC‑SHA256). <br>• OWASP Top 10 mitigations (SQLi, XSS, CSRF, etc.). <br>• Regular penetration testing (quarterly). |
| **NFR‑5** | **Data Privacy** | • No user content is retained longer than 30 days unless the user opts‑in for archival. <br>• GDPR‑compliant delete‑request endpoint (`DELETE /v1/content/{content_id}`) removes raw data and derived hashes. |
| **NFR‑6** | **Compliance** | • All third‑party copyright databases used must be licensed appropriately; usage logs must be retained for audit. |
| **NFR‑7** | **Observability** | • Structured logging (JSON) to centralized ELK stack. <br>• Metrics exposed via Prometheus (`/metrics`). <br>• Alerting on error rate > 1 % or latency SLA breach. |
| **NFR‑8** | **Maintainability** | • Codebase follows Clean Architecture; each service ≤ 2 k LOC. <br>• 80 % unit test coverage, 70 % integration test coverage. <br>• CI pipeline runs lint, tests, and security scans on every PR. |
| **NFR‑9** | **Internationalization** | UI and API error messages must be available in English and Spanish; extensible to additional locales. |
| **NFR‑10** | **Documentation** | OpenAPI 3.0 spec for all public endpoints. SDKs (Python, Node.js) generated and published to PyPI/npm. |
| **NFR‑11** | **Cost Efficiency** | Cloud resource usage (CPU, storage) must stay ≤ $0.10 per analysis on average (target). Auto‑scale down to zero during off‑peak hours for non‑critical workers. |

---

## 4. Constraints  

1. **Legal Data Sources** – All copyright reference datasets must be sourced under licenses permitting commercial use (e.g., CC‑BY, public domain, or paid agreements).  
2. **Maximum Content Size** – API must reject payloads > 100 MB with HTTP 413.  
3. **Technology Stack** – Backend services must be implemented in Go 1.22 or Rust 1.75; front‑end in React 18.  
4. **Deployment** – Must run on AWS (EKS, S3, RDS PostgreSQL, DynamoDB for fast hash look‑ups).  
5. **Third‑Party Licensing** – Any marketplace integration must use OAuth2 client‑credentials flow; no storage of user payment data (PCI compliance out of scope).  

---

## 5. Assumptions  

| ID | Assumption |
|----|------------|
| **A‑1** | Users have the legal right to submit the content for analysis (they own it or have permission). |
| **A‑2** | Third‑party copyright databases provide an API with ≤ 200 ms response time for hash look‑ups. |
| **A‑3** | The SaaS will operate primarily in North America and Europe; latency requirements are based on these regions. |
| **A‑4** | Users will handle any downstream licensing purchases; content‑shield only facilitates the link. |
| **A‑5** | The system will not perform deep semantic analysis (e.g., AI‑generated similarity) beyond hash/keyword matching in the MVP. |
| **A‑6** | Billing will be handled via Stripe; integration is considered out‑of‑scope for this document but must expose usage metrics. |

---

## 6. Acceptance Criteria Summary  

- All functional requirements FR‑1 – FR‑12 are implemented and pass automated integration tests.  
- Non‑functional targets NFR‑1 – NFR‑11 are verified in staging with load‑testing (k6) and security scanning (Snyk).  
- Documentation (OpenAPI spec, SDKs, user guides) is published and versioned.  
- Legal compliance checklist signed off by counsel before public launch.  

---  

*Prepared by: Senior Product/Engineering Lead – content‑shield*  
*Date: 2026‑06‑17*
