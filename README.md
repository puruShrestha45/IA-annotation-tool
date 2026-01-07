# Interview Agent Annotation Tool

This project provides a professional annotation studio for human review, correction, and verification of AI-evaluated interview datasets.

## Data Source
The dataset for this tool can be accessed here: [Google Drive Data Link](https://drive.google.com/drive/folders/1AdsTnO2PpG6lQ6oB5bDVo0YsUjlfcWmV?usp=drive_link)

## Getting Started

### Prerequisites
- Python 3.10+
- `uv` (recommended for dependency management)

### Installation
1. Clone the repository.
2. Install dependencies:
   ```bash
   uv sync
   ```

### Running the Annotation Tool
To start the web application:
```bash
uv run uvicorn web_app:app --host 0.0.0.0 --port 8000 --reload
```
Once running, you can access the interface at `http://localhost:8000`.

## Data Processing

### Main Conversion Script
- **`convert.py`**: The primary script used to process raw interview data into the structured format required by the annotation tool.
- **`ia_gt_creation.ipynb`**: The Jupyter Notebook version of `convert.py`, useful for interactive development and debugging of the conversion logic.

### Exploration and Filtering
- **`sample.ipynb`**: Contains initial logic for loading the dataset and performing basic filtering or sanity checks on the data.

## Metrics & Accuracy
Calculations are performed based on the `ground_truth` and `output` fields within the `system` role messages.

### Detailed Metrics Script
To get a precise breakdown of accuracy by class (Continuation, New Question, Interview End) and location (Nepal, US):
```bash
python3 scripts/detailed_metrics.py
```
This script only considers **verified** and **non-skipped** interviews and respects the "Interview End" signal.

## Features
- **Sidebar Navigation**: Easily browse through hundreds of interview records with status indicators.
- **Verification Workflow**: Mark interviews as verified or skipped to update the global metrics.
- **3-Column Layout**: Metadata/Plan on the left, full conversation stream in the middle, and interactive classification cards for easy adjustment of ground truth.
- **Global Accuracy Tracking**: Real-time updates of system performance as you annotate.
