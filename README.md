# Scientific Paper Analysis Pipeline

A reproducible research software pipeline that analyzes open-access scientific papers using [Grobid](https://github.com/kermitt2/grobid).

## What it does

1. **Parse PDFs** — sends papers to a Grobid server and obtains structured TEI-XML.
2. **Extract abstracts** — extract the abstract text from each paper.
3. **Keyword cloud** — generates a word cloud image from all abstracts.
4. **Figure counting** — counts `<figure>` elements per paper and produces a bar chart.
5. **URL extraction** — collects every URL/link mentioned in each paper.

## Project structure

```
├── config/
│   └── config.yaml          # all configurable settings
├── data/
│   └── papers/              # place your 10 PDF files here
├── output/
│   ├── figures/             # generated visualizations
│   └── results/             # XML, JSON, and CSV outputs
├── src/
│   ├── parse_pdfs.py        # Grobid PDF parsing
│   ├── extract_abstracts.py # abstract extraction
│   ├── keyword_cloud.py     # word cloud generation
│   ├── count_figures.py     # figure counting + chart
│   ├── extract_urls.py      # URL extraction
│   └── pipeline.py          # runs all steps
├── run_pipeline.py           # runs pipeline.py
├── Dockerfile                # pipeline container image
├── docker-compose.yaml       # Grobid and pipeline services
├── requirements.txt
└── README.md
```

## Quick start (Docker)

It is necessary have **Docker**.

```bash
# 1. Clone the repository
git clone https://github.com/AndreaMejiaCh/assigment1.git
cd assigment1

# 2. Put your 10 PDF papers in the data folder
#    cp /path/to/your/papers/*.pdf data/papers/

# 3. Run Grobid + pipeline 
docker compose up --build
```

Docker Compose will:
- Start the Grobid server.
- Build the pipeline image and install all Python dependencies.
- Mount `data/papers/` as input and `output/` for results.
- Run the full 5-step pipeline.

Results will appear in the `output/` folder.

To clean up:

```bash
docker compose down
```

## Alternative: run without Docker

### Prerequisites

- **Python 3.10+**
- **Grobid server** running locally (default: `http://localhost:8070`)

#### Starting Grobid with Docker

```bash
docker pull lfoppiano/grobid:0.8.1
docker run --rm -p 8070:8070 lfoppiano/grobid:0.8.1
```

### Installation

```bash
# 1. Create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows

# 2. Install dependencies
pip install -r requirements.txt
```

### Usage

1. Place **10 open-access PDF papers** in `data/papers/`.
2. Make sure the Grobid server is running (see above).
3. Run the pipeline:

```bash
python run_pipeline.py
```

To use a custom configuration file:

```bash
python run_pipeline.py --config path/to/config.yaml
```

## Outputs

| File | Description |
|------|-------------|
| `output/results/*.xml` | TEI-XML from Grobid |
| `output/results/abstracts.json` | Extracted abstracts |
| `output/results/figure_counts.csv` | Figure count per paper |
| `output/results/urls.json` | URLs found in each paper |
| `output/figures/keyword_cloud.png` | Word cloud visualization |
| `output/figures/figure_counts.png` | Bar chart of figures per paper |

## Configuration

All settings are in `config/config.yaml`:

- **grobid.server_url** — Grobid endpoint (default `http://localhost:8070`)
- **paths.input_dir / output_dir / figures_dir** — I/O directories
- **wordcloud.\*** — word cloud appearance (size, colors, max words)
- **plots.\*** — chart appearance (bar color, DPI)
