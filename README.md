# Job Market Analysis

A Python instrument for analyzing job market data (Data & AI roles) using local/remote LLMs (Ollama) and visualizing the results.

## 🚀 Features
- **Data Ingestion**: detailed JSONL processing.
- **AI Analysis**: Extracts "Core Requirements", "Nice-to-Haves", and "Seniority" using Gemma 3 (via Ollama).
- **Visualization**: Interactive Streamlit dashboard.
- **Architecture**: Domain-Driven Design (DDD) for scalability.

## 🛠️ Setup

### 1. Prerequisites
- Python 3.12+
- `uv` package manager

### 2. Installation
```bash
# Initialize project and install dependencies
uv sync
```

### 3. Configuration
1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
2. Edit `.env` to point to your Ollama instance:
   ```ini
   # If running Ollama closely on a different machine:
   OLLAMA_BASE_URL=http://<YOUR_LINUX_IP>:11434/v1
   OLLAMA_MODEL=gemma3
   ```

## 🏃 Usage

### Analyze Jobs
Process the raw job descriptions in `data/raw_jobs.jsonl`:
```bash
uv run main.py
# Output will be saved to data/analyzed_jobs.jsonl
```

### Dashboard
Launch the visualization tool:
```bash
uv run streamlit run dashboard.py
```

## 🧪 Testing
A sample file is included in `data/raw_jobs.jsonl`. You can run the analysis immediately to verify your setup.
