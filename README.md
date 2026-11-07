# INSIGHT AI — AI-Powered Data Analyst

> **Your data, understood.**  
> *Upload your data. Ask questions. Discover insights.*

---

## 🌟 Overview

**INSIGHT AI** is an AI-powered data analysis application that allows users to upload CSV and Excel datasets and explore them through natural-language conversations.

Instead of manually writing queries or navigating complex spreadsheets, users can ask questions, generate visualizations, identify anomalies, inspect data quality, and discover meaningful business insights.

INSIGHT AI combines deterministic data-processing tools with an LLM-powered analytical assistant to make data exploration more accessible and explainable.

### What makes INSIGHT AI different?

- **Data-backed answers:** Numerical calculations and aggregations are performed using Python data-processing libraries and DuckDB rather than relying on the LLM to calculate results.
- **Structured AI tool calling:** The Groq-powered AI assistant can inspect dataset information and use analytical tools to answer user questions.
- **Interactive data exploration:** Users can explore datasets through natural-language questions, SQL queries, and visualizations.
- **Multi-user authentication:** Supports Google Sign-In, Email OTP, and Email/Password authentication.
- **Session-based conversations:** Maintains conversational context during an analysis session.
- **Explainable analysis:** Provides explanations for analytical results, data-quality issues, and detected anomalies.

---

## ✨ Key Features

### 1. AI-Powered Natural Language Analysis

Ask questions about uploaded datasets using everyday language.

Example questions:

- Which region has the highest revenue?
- What are the monthly sales trends?
- Which products are underperforming?
- Show the top five customers by revenue.
- Compare revenue across different categories.
- Identify unusual values in the dataset.

The AI assistant uses structured analytical tools to retrieve and process relevant data before generating responses.

### 2. CSV and Excel Upload

- Upload CSV and Excel files.
- Support multiple datasets.
- Drag-and-drop file upload interface.
- File validation and dataset preview.
- Maximum upload size configurable through environment variables.
- Parquet-based storage for uploaded datasets.

### 3. AI Agent with Tool Calling

INSIGHT AI uses Groq Cloud API with the Llama 3.3 70B model.

The analytical workflow includes:

1. Understand the user's question.
2. Inspect available dataset information.
3. Select an appropriate analytical tool.
4. Execute the calculation using Python or DuckDB.
5. Process the tool output.
6. Generate a natural-language explanation.

The LLM interprets questions and coordinates analytical tools, while numerical results are computed by the underlying data-processing libraries.

### 4. Interactive SQL Workspace

- Execute analytical SQL queries using DuckDB.
- Generate SQL queries from natural-language instructions.
- Explore uploaded datasets using SQL.
- Display query results in a structured format.

### 5. Explainable Anomaly Detection

INSIGHT AI provides statistical anomaly detection using:

- Interquartile Range (IQR).
- Z-score analysis.

The application identifies unusual observations and provides explanations based on statistical deviations.

### 6. Automated Data Quality Analysis

Evaluate dataset quality through:

- Missing-value detection.
- Duplicate record analysis.
- Column cardinality checks.
- Data hygiene indicators.
- Overall data-quality score.
- Recommendations for improving dataset quality.

### 7. Data Visualization Studio

Generate interactive charts to understand patterns and relationships in datasets.

Supported chart types:

| Chart | Purpose |
|---|---|
| Bar Chart | Compare categorical values |
| Horizontal Bar | Compare categories with long labels |
| Line Chart | Analyze trends over time |
| Pie Chart | Understand category proportions |
| Scatter Plot | Explore relationships between variables |
| Histogram | Examine data distributions |
| Box Plot | Understand spread and outliers |

Visualizations are generated using Plotly.

### 8. Conversation Context

- Maintain conversational context during an analysis session.
- Ask follow-up questions about previously analyzed data.
- Use session-specific analytical memory.

---

## 🔐 Authentication and Security

INSIGHT AI includes an authentication module with three sign-in methods.

### Google Sign-In

- Google Identity Services integration.
- Backend verification of Google ID tokens.
- User account provisioning using verified identity information.

### Email OTP Authentication

- Cryptographically generated six-digit OTP.
- OTP stored as a hash rather than raw text.
- Five-minute OTP expiration.
- Sixty-second resend cooldown.
- Maximum five failed verification attempts.
- OTP invalidation after successful verification.
- SMTP-based email delivery.

### Email and Password Authentication

- Password hashing using bcrypt with cost factor 12.
- Password complexity validation.
- Email verification through OTP.
- Password reset using OTP verification.
- Support for setting an initial password on eligible passwordless accounts.

### Session Management

- JWT-based access tokens.
- Short-lived access-token sessions.
- Refresh-token rotation.
- HttpOnly and SameSite cookie-based session handling.
- Sign-out and session revocation.

### Multi-User Data Isolation

The backend uses authenticated user identity and dataset ownership checks to restrict access to user-specific data.

Protected analytical operations validate dataset ownership before allowing access, modification, or deletion.

**Security note:** Security hardening is ongoing. The DuckDB SQL execution layer still requires additional protection against external-file access before the application should be exposed to untrusted users or deployed publicly.

---

## 🏗️ System Architecture

```text
                 React + TypeScript + Vite
                           |
                    REST API / SSE
                           |
                    FastAPI Backend
                           |
          +----------------+----------------+
          |                |                |
      Auth Module      AI Analyst       Data Services
          |                |                |
      JWT / OTP         Groq LLM        Pandas / NumPy
      Google Login      Tool Calling         |
          |                |              DuckDB
          +----------------+----------------+
                           |
                    SQLite Metadata
                           |
                    Parquet Storage
                           |
                  Plotly Visualizations
```

### Architecture Components

| Component | Responsibility |
|---|---|
| React Frontend | User interface and data exploration |
| FastAPI Backend | API endpoints and application logic |
| Authentication Module | User identity, sessions, and access control |
| Groq LLM | Natural-language understanding and tool selection |
| Pandas / NumPy | Data processing and numerical calculations |
| DuckDB | Analytical SQL execution |
| SQLite | User and application metadata |
| Parquet | Columnar dataset persistence |
| Plotly | Interactive data visualization |

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| UI and State | Zustand, Lucide React, Axios |
| Visualization | Plotly.js |
| Backend | Python 3.11, FastAPI, Pydantic v2 |
| Data Processing | Pandas, NumPy, SciPy |
| Analytical Database | DuckDB |
| Metadata Database | SQLite, SQLAlchemy |
| AI / LLM | Groq Cloud API, Llama 3.3 70B |
| Authentication | JWT, bcrypt, Google Identity Services, Email OTP |
| Storage | Parquet |
| Testing | Pytest |

---

## 📂 Project Structure

The repository is organized into separate frontend and backend applications.

```text
insight-ai/
│
├── backend/
│   ├── agents/
│   ├── auth/
│   ├── routes/
│   ├── services/
│   ├── tests/
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   └── ...
│   ├── index.html
│   ├── package.json
│   └── .env.example
│
├── .gitignore
├── pytest.ini
└── README.md
```

---

## 🚀 Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.11
- Node.js and npm
- Git
- Groq API key
- Google OAuth Client ID (for Google Sign-In)
- Gmail App Password (for SMTP-based OTP delivery)

### 1. Clone the Repository

```bash
git clone https://github.com/Nidheeshgit/insight-ai.git
cd insight-ai
```

### 2. Backend Setup

Open a terminal:

```cmd
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

For Linux/macOS:

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Backend Environment Variables

Create a `.env` file inside the `backend` directory using the provided `.env.example` as a template.

Configure the required values:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile

GOOGLE_CLIENT_ID=your_google_client_id

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_gmail_app_password
EMAIL_FROM=INSIGHT AI <your_email@gmail.com>

JWT_SECRET_KEY=generate_a_secure_random_secret
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
COOKIE_SECURE=false

DATABASE_URL=sqlite:///insight_ai_meta.db
MAX_FILE_SIZE_MB=50

FRONTEND_URL=http://localhost:5173
BACKEND_URL=http://localhost:8000
```

Use your own credentials. Never commit `.env` files or expose API keys, passwords, or secret tokens in the repository.

### 4. Start the Backend

```cmd
uvicorn main:app --reload --port 8000
```

Backend API:

`http://localhost:8000`

Interactive API documentation:

`http://localhost:8000/docs`

### 5. Frontend Setup

Open a second terminal:

```cmd
cd frontend
npm install
```

Create the frontend `.env` file using the frontend environment example.

Configure:

```env
VITE_API_URL=http://localhost:8000
VITE_GOOGLE_CLIENT_ID=your_google_client_id
```

The Google Client ID must match the backend configuration.

### 6. Start the Frontend

```cmd
npm run dev
```

Frontend application:

`http://localhost:5173`

---

## 🧪 Automated Testing

The project includes automated backend tests covering authentication, data analysis, SQL operations, visualization, and other application functionality.

**Latest verified test result: 59 passed, 2 warnings.**

Run the test suite from the backend directory:

```cmd
cd backend
python -m pytest tests/ -v
```

### Test Coverage

| Test Module | Coverage |
|---|---|
| `test_auth.py` | Signup, OTP, password authentication, password reset, token verification |
| `test_upload.py` | File upload, parsing, preview, and deletion |
| `test_quality.py` | Data-quality scoring and missing-value checks |
| `test_anomaly.py` | IQR and Z-score anomaly detection |
| `test_sql.py` | SQL execution and query validation |
| `test_visualization.py` | Chart generation and column classification |
| `test_crit01_bola.py` | Dataset ownership and cross-user access protection |

*Test results may vary depending on the environment and configuration.*

---

## 💡 Example Use Cases

After uploading a dataset, users can ask:

**Business Analysis**
- Which region generated the highest revenue?
- What are the top five products by sales?
- Which customers contribute the most revenue?

**Trend Analysis**
- Show monthly revenue trends.
- Compare sales across categories.
- Identify periods of declining performance.

**Data Quality**
- Are there missing values?
- Find duplicate records.
- Give me an overall data-quality report.

**Anomaly Detection**
- Detect unusual revenue values.
- Identify outliers using IQR.
- Explain why a record was flagged.

**SQL and Visualization**
- Generate a SQL query for total revenue by region.
- Create a bar chart comparing categories.
- Plot monthly sales trends.

---

## ⚠️ Known Limitations

- Analytical accuracy depends on dataset quality, column interpretation, and the correctness of the selected analytical operations.
- LLM-generated explanations may still require human verification.
- SQL execution security requires further hardening before untrusted public use.
- SMTP and external API integrations require valid credentials and network access.
- Performance depends on dataset size and available system resources.

---

## 🔮 Future Improvements

Potential future enhancements include:

- Advanced SQL security and query sandboxing.
- Forecasting and predictive analytics.
- Automated dashboard generation.
- Advanced multi-dataset relationships and joins.
- Improved anomaly detection techniques.
- Streaming response improvements.
- Caching and performance optimization.
- Authentication rate limiting.
- Observability and structured application logging.
- Docker-based deployment.
- Cloud deployment and scalable storage.
- Evaluation framework for AI-generated analytical responses.

---

## 📦 Deliverables

The project repository includes:

- Frontend source code.
- Backend source code.
- Authentication implementation.
- AI analytical agent and tool integrations.
- Data-processing and visualization modules.
- Automated backend tests.
- Environment configuration examples.

Additional submission materials can include application screenshots, a short demonstration video, and an architecture diagram.

---

## 👨‍💻 Author

**INSIGHT AI**

*An AI-powered data analyst built to make data exploration easier, faster, and more accessible.*

---

## 📄 License

Add your preferred open-source license before distributing this project publicly.
