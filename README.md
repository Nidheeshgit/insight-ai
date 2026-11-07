# INSIGHT AI — Production-Grade AI Data Analyst

> **Your data, understood.**  
> *Turn raw datasets into meaningful decisions.*

---

## 🌟 Overview

**INSIGHT AI** is a complete, enterprise-grade, autonomous AI Data Analyst SaaS application with production authentication and strict multi-user data isolation. Users upload CSV or Excel spreadsheets and explore their data through conversational inquiries, automated data quality scoring, statistical anomaly scans, and full DuckDB-powered SQL execution.

Unlike simple wrapper chatbots, INSIGHT AI behaves like a seasoned principal data scientist:
- **Zero Hallucinated Numbers**: All numerical metrics, aggregations, and trends are calculated directly by deterministic Python (Pandas/NumPy) and DuckDB vector engines.
- **Strictly Controlled Tool Calling**: The Groq agent (Llama 3.3 70B) inspects the actual dataset schema, invokes structured tools with validated Pydantic schemas, and synthesizes answers based only on verified computation outputs.
- **Enterprise Authentication & Multi-Tenant Isolation**: Complete authentication module supporting Google Sign-In, 6-digit Email OTP, and Email/Password with Argon2/bcrypt hashing, rotating refresh tokens, and strict ownership validation on every dataset.
- **No Arbitrary `exec()`**: No dangerous dynamic Python execution. Every calculation runs through isolated, whitelisted analytical primitives.
- **Real-Time Streaming**: Token-by-token reasoning streamed over Server-Sent Events (SSE) alongside dynamic Plotly visualizations.

---

## 🔐 Authentication Module

INSIGHT AI provides three enterprise authentication methods:

### 1. Google OAuth 2.0 / OpenID Connect
- Official Google Identity Services integration.
- Backend token verification using `google.oauth2.id_token.verify_oauth2_token`.
- Automatically provisions user accounts with verified email, name, and profile picture.
- Seamless one-click sign-in for existing users.

### 2. Passwordless 6-Digit Email OTP
- Secure 6-digit cryptographically generated one-time code (`secrets.randbelow`).
- Stored as a salted SHA-256 hash — **raw OTP is never stored or exposed in logs/responses**.
- 5-minute time-to-live (TTL).
- 60-second cooldown rate limit between resends.
- Maximum 5 failed attempts before code invalidation.
- Immediate invalidation on successful verification (replay protection).
- Transactional delivery via SMTP (HTML branded email) with development simulated logging fallback.

### 3. Email & Password Authentication
- Salted bcrypt password hashing with cost factor 12.
- Password complexity enforcement (minimum 8 characters, letters, and numbers).
- Email verification via OTP required before password login is activated.
- Account enumeration protection (generic response times and messages for invalid credentials and password reset).
- Secure password reset flow utilizing verified OTP verification.

### 4. Session & Multi-User Data Isolation
- Short-lived JWT access tokens (30 minutes) + Rotating refresh token sessions (7 days) stored in secure HttpOnly SameSite cookies.
- Complete revocation upon sign out.
- **Strict Multi-User Isolation**: Every dataset and analysis history is linked to `user_id`. Attempting to access, query, or delete another user's dataset results in an immediate **403 Forbidden** error.

---

## 🎨 Color Architecture (Design Philosophy)

> **TWO COLORS DO 90% OF THE WORK. ONE UNEXPECTED COLOR DOES THE REMAINING 10%.**

- **Primary Canvas (90%)**:
  - **Navy** (`#17243A`): Dominant background for navigation, deep contrast typography, structure.
  - **Creamy Ivory** (`#F5F0E6`): Core application surface, soft on the eyes, premium tactile warmth.
- **Secondary Analytical Support**:
  - **Forest Green** (`#183F35`): Trust markers, high data quality scores, positive analytical cards.
  - **Beige** (`#E9DFC9`): Subtle structural borders, card dividers, table headers.
- **Unexpected Accents (10%)**:
  - **Coral** (`#F07868`): Primary calls-to-action, active highlights, AI agent sparks, anomaly callouts.
  - **Electric Purple** (`#9857F5`): SQL workspace syntax highlights, distribution chips, secondary tags.

---

## 🏗️ System Architecture

```text
       React + Vite Frontend (TypeScript + Tailwind)
                            │
               HTTP / REST & SSE Streaming
                            ▼
               FastAPI Production Backend
                            │
             ┌──────────────┼──────────────┐
             ▼              ▼              ▼
       Groq AI Agent    Auth Engine    DuckDB Engine
   (Tool/Function Call) (JWT/OTP/OAuth) (Vector SQL)
             │              │              │
    ┌────────┴────────┐     ▼              ▼
    ▼                 ▼  User Session   SQLite Metadata
Pandas / NumPy    Plotly (Rotating)    (Parquet mapping)
 (Calculations)    (Visuals)
```

---

## 🚀 Key Modules & Capabilities

1. **Authentication Screens**:
   - `/login`: Tabbed interface for Password and Email OTP, Google Sign-In, show/hide password, and links to signup/forgot-password.
   - `/signup`: Full name, email, password complexity check, terms confirmation, Google Sign-In.
   - `/verify-otp`: 6 individual auto-advancing digit boxes, paste support, 60s cooldown timer, invalid/expired states.
   - `/forgot-password`: Dual-step reset flow (send OTP -> enter OTP + new password).
2. **AI Analyst Workspace**:
   - Natural language inquiries answered with deterministic calculations and Plotly charts.
   - Multi-turn conversational memory with Groq Llama 3.3 70B.
3. **Multi-Dataset & Parquet Persistence**:
   - Drag-and-drop CSV/XLSX/XLS up to 50MB. Columnar Parquet disk storage.
4. **DuckDB SQL Workspace**:
   - Millisecond-speed columnar queries with read-only AST firewall and AI SQL synthesis.
5. **Explainable Anomaly Detection**:
   - Dual algorithm (IQR & Z-score) with deviation explanations and outlier scatter charts.
6. **Automated Data Quality Audit**:
   - 0–100% health scoring with missingness ratios, cardinality traps, and hygiene tips.
7. **Visualizations Studio**:
   - 7 chart types (Bar, Horizontal Bar, Line, Pie, Scatter, Histogram, Box plot) using custom brand color sequence.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, Plotly.js, Lucide React, Zustand, Axios, Google Identity Services |
| **Backend** | Python 3.11, FastAPI, Pydantic v2, PyJWT, bcrypt, google-auth, SQLAlchemy, Pandas, NumPy, Scipy |
| **Analytical DB** | DuckDB (embedded vectorized SQL engine) |
| **Metadata DB** | SQLite (`insight_ai_meta.db`) |
| **AI / LLM** | Groq Cloud API (`llama-3.3-70b-versatile` / tool calling) |
| **Containers** | Docker, Docker Compose, Nginx |

---

## 🏁 Quickstart & Installation

### 1. Backend Setup
```bash
cd backend

# Create & activate a virtual environment
python -m venv venv
.\venv\Scripts\activate   # Windows
# source venv/bin/activate # Linux/macOS

# Install dependencies
pip install -r requirements.txt

# Run the backend
uvicorn main:app --reload --port 8000
```
Swagger API docs: `http://localhost:8000/docs`

### 2. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start Vite dev server
npm run dev
```
Dashboard: `http://localhost:5173`

---

## 🧪 Automated Testing

INSIGHT AI includes an extensive test suite with **43 passing unit and integration tests**:

```bash
cd backend
python -m pytest tests/ -v
```

Test coverage includes:
- `tests/test_auth.py`:
  - Signup flow & email OTP generation
  - Duplicate email rejection
  - Password complexity validation
  - OTP verification, expiration, attempt limits, and resend cooldowns
  - Password login & invalid credential rejection
  - Passwordless email OTP authentication
  - Password reset through OTP
  - Protected route token verification
  - **Multi-user dataset isolation & cross-account 403 authorization defense**
- `tests/test_upload.py`: File parsing, preview, metadata persistence, deletion
- `tests/test_quality.py`: Hygiene index, missingness ratios, duplicate audits
- `tests/test_anomaly.py`: IQR and Z-score outlier classification
- `tests/test_sql.py`: Safe SELECT execution, AST keyword firewall, SQL synthesis
- `tests/test_visualization.py`: 7 chart generation types & column classification
