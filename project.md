# Interview Agent Annotation Tool

## Project Context
This tool is a **FastAPI + Vue.js** web application designed for human review, correction, and annotation of datasets used for evaluating an AI agent for the Interview Agent project. The dataset contains technical interview conversation history and system evaluations.

## Data Structure
The tool works with a single master JSON file (`data/processed_valid_interviews.json`) containing a list of interview records. Each record includes:

- **metadata**:
    - `_id`: Unique identifier
    - `interviewer_name`: Name of the recruiter
    - `interviewee_name`: Name of the candidate
    - `candidate_location`: Location (e.g., "Nepal", "US")
    - `verified`: Boolean flag indicating if the record has been reviewed and saved.
- **interview_plan**: List of objects with `id`, `question` (or `text`), and `follow_up` (string) or `follow_ups` (list).
- **conversation**: List of objects representing the dialogue stream:
    - **Roles**: `interviewer`, `interviewee`, `system`
    - **System Blocks**:
        - `output`: `[Classification_Label, Question_Index, Is_Follow_Up_Boolean]` (Model Prediction - Immutable)
        - `ground_truth`: `[Classification_Label, Question_Index, Is_Follow_Up_Boolean]` (Human Annotation - Editable)
        - `input`: Contextual messages sent to the model (for reference).

## Key Features
- **Multi-Interview Workflow**:
    - **Navigation Sidebar**: Browse all interviews from the master list.
    - **Status Indicators**: Visual cues (e.g., green checkmarks) for verified interviews.
    - **3-Column Studio Layout**:
        - **Navigation (Left)**: Scrollable list of interviews with status indicators.
        - **Context (Center)**: Metadata & Interview Plan. Fixed scrollable area for reference.
        - **Workspace (Right)**: Conversation stream. Main annotation interface.
- **Annotation Interface**:
    - **Chat Bubbles**: Distinct styles for Interviewer vs. Interviewee.
    - **System Cards**: Elegant cards displaying Model Prediction vs. Editable Ground Truth.
    - **Mismatch Detection**: Visual alerts when Ground Truth differs from Prediction.
- **Data Persistence**:
    - **Load**: Reads the master list from the server.
    - **Save**: Updates specific interview records in the master file and marks them as `verified`.
- **Metrics**:
    - **Global Accuracy**: Top-bar display of overall classification accuracy across the dataset.

## Technology Stack
- **Backend**: FastAPI (Python)
- **Frontend**: Vue.js 3 (CDN), Tailwind CSS
- **Storage**: Local JSON file I/O
