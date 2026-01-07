import json
import os
import shutil
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

app = FastAPI()

# Setup templates
templates = Jinja2Templates(directory="templates")

DATA_FILE = "data/processed_valid_interviews.json"

# In-memory storage for the loaded data
INTERVIEW_DATA = []


def load_master_data():
    """Load the master JSON file into memory on startup."""
    global INTERVIEW_DATA
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            INTERVIEW_DATA = json.load(f)
        print(f"Loaded {len(INTERVIEW_DATA)} interviews from {DATA_FILE}")
    else:
        print(f"Warning: {DATA_FILE} not found. Starting with empty list.")
        INTERVIEW_DATA = []


# Load data immediately
load_master_data()


class SaveRequest(BaseModel):
    id: str
    data: dict  # The full interview object (or at least conversation + metadata that changed)


def calculate_global_accuracy(data):
    """Calculate overall system accuracy across all VERIFIED (and not SKIPPED) interviews."""
    total_system = 0
    correct_system = 0

    for interview in data:
        meta = interview.get("metadata", {})
        # Only count verified interviews that are NOT skipped
        if not meta.get("verified", False) or meta.get("skipped", False):
            continue

        conversation = interview.get("conversation", [])
        for msg in conversation:
            if msg.get("role") == "system":
                total_system += 1
                p = msg.get("output", ["N/A", -1, False])
                g = msg.get("ground_truth", p)  # Default to prediction if GT missing

                # Check match
                if (
                    (p[0] == g[0])
                    and (int(p[1]) == int(g[1]))
                    and (bool(p[2]) == bool(g[2]))
                ):
                    correct_system += 1

    accuracy = (correct_system / total_system * 100) if total_system > 0 else 0.0
    return {
        "accuracy": round(accuracy, 2),
        "total_blocks": total_system,
        "correct_blocks": correct_system,
    }


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/interviews")
async def get_interviews():
    """Return a lightweight list of interviews for the sidebar."""
    summary_list = []
    for interview in INTERVIEW_DATA:
        meta = interview.get("metadata", {})
        summary_list.append(
            {
                "id": meta.get("_id"),
                "interviewee_name": meta.get("interviewee_name", "Unknown"),
                "interviewer_name": meta.get("interviewer_name", "Unknown"),
                "verified": meta.get("verified", False),
                "skipped": meta.get("skipped", False),
                "location": meta.get("candidate_location", "Unknown"),
            }
        )

    # Also return global metrics
    metrics = calculate_global_accuracy(INTERVIEW_DATA)

    return {"list": summary_list, "metrics": metrics}


@app.get("/api/interview/{id}")
async def get_interview_detail(id: str):
    """Return the full detail of a specific interview."""
    for interview in INTERVIEW_DATA:
        if interview.get("metadata", {}).get("_id") == id:
            return interview
    raise HTTPException(status_code=404, detail="Interview not found")


@app.post("/api/save")
async def save_interview(payload: SaveRequest):
    """Update a specific interview and persist to disk."""
    global INTERVIEW_DATA
    target_id = payload.id
    new_data = payload.data

    found = False
    for i, interview in enumerate(INTERVIEW_DATA):
        if interview.get("metadata", {}).get("_id") == target_id:
            # Update the in-memory record
            # Ensure we mark it as verified (if not explicitly marking as skipped, but let frontend handle fields)
            if "metadata" not in new_data:
                new_data["metadata"] = interview.get("metadata", {})

            # Trust the frontend data for skipped/verified status
            # If verify button pressed, it sets verified=True
            # If skip button pressed, it sets verified=True, skipped=True

            INTERVIEW_DATA[i] = new_data
            found = True
            break

    if not found:
        raise HTTPException(status_code=404, detail="Interview ID not found to update")

    # Persist to disk
    try:
        # Create backup just in case
        if os.path.exists(DATA_FILE):
            shutil.copy(DATA_FILE, f"{DATA_FILE}.bak")

        with open(DATA_FILE, "w") as f:
            json.dump(INTERVIEW_DATA, f, indent=2)

        return {"status": "success", "verified": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save to disk: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    # Reload=True is useful for dev, but we are running in a script
    uvicorn.run(app, host="0.0.0.0", port=8000)
