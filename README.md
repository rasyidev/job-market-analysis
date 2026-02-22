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

## 🧠 Skill Extraction
We implemented a robust **Two-Pass Hybrid Skill Extractor** to map raw job descriptions to a standardized taxonomy:
1. **Pass 1 (Regex & Boundaries)**: Extracts absolute exact matches using word boundaries and handles complex symbols (like `C++` or `C#`) using zero-width lookarounds to avoid consuming punctuation.
2. **Pass 2 (Fuzzy N-Grams)**: Employs `rapidfuzz` to evaluate candidates that missed exact matching, enforcing strict word-level intersections, length similarity checks, and job-title suppression (e.g., ignoring "Machine Learning" if the next word is "Engineer").

## 🏃 Usage

### Analyze Jobs
Process the raw job descriptions in `data/raw_jobs.jsonl`:
```bash
uv run python -m src.presentation.cli
# Output will be saved to data/analyzed_jobs.jsonl
```

### Dashboard
Launch the visualization tool:
```bash
uv run streamlit run src/presentation/dashboard.py
```

## 🧪 Testing
We maintain a rigorous evaluation suite for the extraction pipelines:
```bash
# Run the core 20 edge-case test suite:
uv run python tests/test_hybrid_extractor.py

# Run the generative 100-case real-world scenario suite (100% Pass Rate):
uv run python tests/run_large_suite.py
```
A sample file is also included in `data/raw_jobs.jsonl` to run the active pipeline immediately.
