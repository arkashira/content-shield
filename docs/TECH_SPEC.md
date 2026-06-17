# TECH_SPEC.md – content‑shield
**Version:** 1.0.0  
**Last Updated:** 2026‑06‑17  
**Owner:** Senior Product/Engineering Lead – Axentx  

---  

## 1. Overview
**content‑shield** is a multi‑tenant SaaS platform that automatically analyses user‑provided digital assets (text, images, audio, video, code snippets, etc.) and returns a clear licensing/rights report. It reduces legal exposure for developers, product teams, and entrepreneurs by:

* Detecting copyrighted material, public‑domain works, and Creative‑Commons licenses.  
* Generating a **Clearance Certificate** that can be attached to the original asset.  
* Providing an API‑first integration model for CI/CD pipelines, CMSs, IDE plugins, and low‑code platforms.  

The system is built to be **privacy‑first**, **scalable**, and **compliant** with GDPR, CCPA, and DMCA safe‑harbor requirements.

---  

## 2. High‑Level Architecture  

```
+-------------------+        +-------------------+        +-------------------+
|   Client Apps     | <--->  |   API Gateway     | <--->  |   Auth Service    |
| (Web UI, SDKs,    |        | (Kong/Envoy)      |        | (OAuth2/OIDC)    |
|  CI/CD, Plugins) |        +-------------------+        +-------------------+
+-------------------+                |                         |
                                      |                         |
                                      v                         v
                           +-------------------+      +-------------------+
                           |  Ingestion Service|      |  Billing Service |
                           |  (FastAPI)        |      | (Stripe SDK)      |
                           +-------------------+      +-------------------+
                                      |
                                      v
                           +-------------------+
                           |  Orchestrator     |
                           |  (Temporal.io)    |
                           +-------------------+
                                      |
          +---------------------------+---------------------------+
          |                           |                           |
          v                           v                           v
+-------------------+   +-------------------+   +-------------------+
|  Text Analyzer    |   |  Image/Video AI   |   |  Code Analyzer    |
|  (spaCy + LLM)    |   |  (CLIP + YOLO)    |   |  (Tree‑Sitter)    |
+-------------------+   +-------------------+   +-------------------+
          |                           |                           |
          v                           v                           v
+-------------------+   +-------------------+   +-------------------+
|  Rights DB (Postgres)   |  Rights DB (Postgres)   |  Rights DB (Postgres) |
+-------------------+   +-------------------+   +-------------------+
          \_______________________   _______________________/
                                  | |
                                  v v
                         +-------------------+
                         |  Reporting Engine |
                         |  (Jinja2 + PDFKit)|
                         +-------------------+
                                  |
                                  v
                         +-------------------+
                         |  Notification Hub |
                         | (SMTP / Slack /   |
                         |  Webhooks)        |
                         +-------------------+
```

### Core Services
| Service | Language / Framework | Responsibility |
|---------|----------------------|----------------|
| **API Gateway** | Kong (Docker) | Rate‑limiting, auth passthrough, request routing |
| **Auth Service** | Go (Echo) + OIDC | User & tenant management, JWT issuance |
| **Ingestion Service** | Python 3.11 (FastAPI) | Accepts uploads, validates MIME, stores raw blobs in object storage |
| **Orchestrator** | Temporal.io (Go workers) | Coordinates multi‑modal analysis, retries, SLA enforcement |
| **Text Analyzer** | Python (spaCy, OpenAI‑compatible LLM) | NLP pipeline → copyright detection, similarity search |
| **Image/Video AI** | Python (PyTorch, CLIP, YOLOv8) | Feature extraction, reverse‑image search, watermark detection |
| **Code Analyzer** | Rust (Tree‑Sitter bindings) | AST parsing, license header extraction, snippet similarity |
| **Reporting Engine** | Python (Jinja2, WeasyPrint) | Generates PDF/HTML clearance certificates |
| **Billing Service** | Node.js (Express) + Stripe SDK | Subscription plans, usage metering |
| **Notification Hub** | Go (Fiber) | Email, Slack, webhook callbacks for results |

---  

## 3. Data Model  

### 3.1 Core Entities (PostgreSQL)

| Table | Primary Key | Important Columns | Description |
|-------|-------------|-------------------|-------------|
| `tenants` | `tenant_id` (UUID) | `name`, `plan_id`, `created_at` | SaaS tenant (company) |
| `users` | `user_id` (UUID) | `tenant_id`, `email`, `hashed_pw`, `role` | End‑users belonging to a tenant |
| `plans` | `plan_id` (UUID) | `name`, `monthly_price_cents`, `max_requests_per_month` | Billing tiers |
| `assets` | `asset_id` (UUID) | `tenant_id`, `owner_user_id`, `mime_type`, `size_bytes`, `s3_key`, `uploaded_at` | Raw user content |
| `analysis_jobs` | `job_id` (UUID) | `asset_id`, `status`, `started_at`, `completed_at`, `worker_type` | Temporal workflow instance |
| `rights_matches` | `match_id` (UUID) | `job_id`, `source_type`, `source_id`, `similarity_score`, `license_type`, `confidence` | Individual detection results |
| `certificates` | `cert_id` (UUID) | `job_id`, `pdf_s3_key`, `issued_at`, `expires_at` | Final clearance document |
| `audit_log` | `log_id` (bigserial) | `tenant_id`, `user_id`, `action`, `timestamp`, `metadata_jsonb` | Immutable audit trail |

### 3.2 Vector Store (pgvector)

* Table `content_vectors` (`vector_id`, `asset_id`, `embedding VECTOR(768)`, `modality`)  
* Used for similarity search across text, image, and code embeddings.

---  

## 4. Key APIs / Interfaces  

All endpoints are versioned under `/api/v1`. JSON payloads, JWT Bearer token authentication.

### 4.1 Auth  

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/auth/login` | Returns JWT |
| `POST` | `/auth/refresh` | Refresh token |
| `POST` | `/auth/register` | Tenant + admin user creation (invite flow) |

### 4.2 Asset Ingestion  

| Method | Endpoint | Request | Response |
|--------|----------|---------|----------|
| `POST` | `/assets` | `multipart/form-data` (file, optional `metadata` JSON) | `{asset_id, upload_url}` |
| `GET` | `/assets/{asset_id}` | – | Asset metadata |

### 4.3 Analysis  

| Method | Endpoint | Request | Response |
|--------|----------|---------|----------|
| `POST` | `/analysis` | `{asset_id, modalities: ["text","image","code"]}` | `{job_id, status}` |
| `GET` | `/analysis/{job_id}` | – | `{status, progress, result_url}` |

### 4.4 Reporting  

| Method | Endpoint | Request | Response |
|--------|----------|---------|----------|
| `GET` | `/certificates/{cert_id}` | – | PDF stream or presigned S3 URL |
| `POST` | `/notifications/webhook` | `{event, payload}` | `202 Accepted` |

### 4.5 Billing  

| Method | Endpoint | Request | Response |
|--------|----------|---------|----------|
| `GET` | `/billing/usage` | – | `{requests_this_month, quota}` |
| `POST` | `/billing/upgrade` | `{plan_id}` | `{subscription_status}` |

---  

## 5. Technology Stack  

| Layer | Technology | Rationale |
|-------|------------|-----------|
| **API Gateway** | Kong (Docker) | Mature plugin ecosystem (rate‑limit, auth, logging) |
| **Auth** | Go + Echo + OIDC | High performance, easy JWT handling |
| **Ingestion** | Python FastAPI | Async I/O, excellent OpenAPI generation |
| **Orchestration** | Temporal.io (Go workers) | Guarantees exactly‑once execution, retries, SLA timers |
| **NLP** | spaCy + OpenAI‑compatible LLM (e.g., LLaMA‑2‑13B) | Fast tokenization + deep semantic matching |
| **Vision** | PyTorch, CLIP (text‑image), YOLOv8 (object detection) | State‑of‑the‑art similarity & watermark detection |
| **Code** | Rust + Tree‑Sitter | Low‑latency parsing, safe memory handling |
| **Vector Store** | PostgreSQL + pgvector extension | Unified relational + ANN search, no extra infra |
| **Object Storage** | MinIO (S3‑compatible) | Self‑hosted, cost‑effective, works locally & cloud |
| **Database** | PostgreSQL 15 (primary), TimescaleDB for audit logs | ACID guarantees, time‑series queries |
| **Reporting** | Jinja2 + WeasyPrint (HTML → PDF) | Template‑driven, easy branding |
| **Notifications** | Go + Fiber + SMTP/Slack/Webhook adapters | Low latency, simple concurrency |
| **Billing** | Node.js + Stripe SDK | Stripe’s robust subscription management |
| **CI/CD** | GitHub Actions + Docker Buildx | Multi‑arch images, automated tests |
| **Observability** | Prometheus + Grafana + Loki (logs) | Metrics, dashboards, alerting |
| **Security** | Open Policy Agent (OPA) for request policies, Trivy for image scanning | Zero‑trust, supply‑chain security |

---  

## 6. Dependencies  

| Dependency | Version | License |
|------------|---------|---------|
| Python | 3.11 | PSF |
| FastAPI | 0.110.0 | MIT |
| spaCy | 3.7.2 | MIT |
| torch | 2.2.0 | BSD‑3 |
| transformers | 4.40.0 | Apache‑2.0 |
| yolov8 | 8.0.0 | AGPL‑3 |
| Rust | 1.77 | MIT/Apache‑2.0 |
| tree‑sitter | 0.20.8 | MIT |
| PostgreSQL | 15 | PostgreSQL |
| pgvector | 0.5.0 | PostgreSQL |
| Temporal.io Server | 1.23 | MIT |
| Kong | 3.5 | Apache‑2.0 |
| Stripe SDK | 12.x | MIT |
| Open Policy Agent | 0.58 | Apache‑2.0 |
| MinIO | latest | Apache‑2.0 |
| Prometheus | 2.50 | Apache‑2.0 |
| Grafana | 10.4 | AGPL‑3 |
| Loki | 3.0 | Apache‑2.0 |

All third‑party libraries are vetted for compatibility with our commercial license policy.

---  

## 7. Deployment & Operations  

### 7.1 Containerisation
All services are packaged as Docker images (multi‑arch: `linux/amd64` & `linux/arm64`). Images are stored in the internal Axentx registry.

### 7.2 Kubernetes Manifest (Helm Chart)
- Namespace: `content-shield`
- Release name: `cs-prod`
- Values include:
  * `replicaCount` per service (API GW 3, Auth 2, Ingestion 4, Workers 6)
  * Resource limits (CPU/Memory) tuned per benchmark (see `benchmarks/` folder)
  * Autoscaling based on Prometheus metrics (`requests_per_second`)

### 7.3 CI/CD Pipeline
1. **Lint & Unit Tests** – `pytest`, `cargo test`, `golangci-lint`.  
2. **Integration Tests** – spin up a local k8s cluster (kind) with all services, run end‑to‑end scenarios.  
3. **Security Scan** – Trivy scan of images, OPA policy check.  
4. **Build & Push** – Docker Buildx → registry.  
5. **Helm Deploy** – to staging; manual approval for prod.

### 7.4 Monitoring & Alerting
- **Metrics**: request latency, job success rate, vector DB QPS, worker queue depth.  
- **Alerts**: job failure > 1%, latency > 2 s, storage > 80 % capacity.  
- **Dashboards**: tenant usage, compliance heat‑map, billing health.

### 7.5 Disaster Recovery
- **PostgreSQL**: Patroni cluster with synchronous streaming replica, daily base backups + WAL archiving.  
- **MinIO**: Erasure‑coded pool across 3 zones, bucket versioning enabled.  
- **Temporal**: Multi‑region namespace with failover.  

### 7.6 Data Privacy
- All raw assets are encrypted at rest (AES‑256) and in transit (TLS 1.3).  
- Tenants can request immediate deletion (`DELETE /assets/{asset_id}`) – cascade removes vectors and analysis results.  
- Retention policy: certificates kept 2 years, audit logs immutable for 7 years.

---  

## 8. Security Considerations  

| Threat | Mitigation |
|--------|------------|
| **Unauthorized API access** | JWT with short‑lived access tokens, OPA policies enforce tenant isolation. |
| **Malicious file upload** | MIME type validation, size limits (max 100 MB), sandboxed workers (gVisor). |
| **Model poisoning** | LLM inference runs in isolated containers; model weights are read‑only and signed. |
| **Data leakage** | No raw content leaves the secure VPC; only embeddings (non‑reversible) stored in vector DB. |
| **DoS attacks** | Kong rate‑limiting per tenant, Temporal back‑pressure, auto‑scaling workers. |
| **Supply‑chain compromise** | SBOM generation, Trivy scanning, signed Docker images, OPA gate for dependencies. |

---  

## 9. Open Issues & Future Work  

| Issue | Owner | Target Milestone |
|-------|-------|------------------|
| Evaluate open‑source LLM alternatives to reduce inference cost (e.g., Mistral‑7B) | ML Team | v1.2 |
| Add audio fingerprinting for music/video clips | Audio Team | v1.3 |
| Implement per‑asset retention policies (customer‑defined) | Product | v1.4 |
| Multi‑language support for NLP (Spanish, Mandarin) | Localization | v1.5 |

---  

## 10. Glossary  

- **Tenant** – Logical customer organization; isolation enforced at DB and storage level.  
- **Asset** – Uploaded user content (file).  
- **Job** – Temporal workflow instance that runs one or more modality analyses.  
- **Certificate** – PDF document summarising rights clearance, signed with platform’s RSA‑4096 key.  
- **Vector Store** – pgvector table storing high‑dimensional embeddings for similarity search.  

---  

*Prepared by the content‑shield engineering team. For any questions or change requests, open an issue in the repository or contact the product owner.*
