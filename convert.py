import json
import os
import pickle
import sys
from datetime import datetime
from typing import List, Optional

INTERVIEWERS = [
    "Nishanta Baidhya",
    "Chetana Mishra",
    "Riju Maharjan",
    "Saroj Gurung",
    "Gabriela Reyes",
    "Olivia Franco",
]

US_TA_INTERVIEWERS = [
    "Gabriela Reyes",
    "Olivia Franco",
]


def get_new_question_starters(history_buckets, transcriptions):
    """
    Identifies main questions, follow-ups, and the interview conclusion
    by mapping question text to their corresponding data buckets.
    """
    question_map = {}

    for index, bucket in enumerate(history_buckets):
        conversation = bucket.get("conversation_detail", "")
        if not conversation:
            continue

        first_line = conversation.split("\n")[0]
        clean_q = first_line.lower().replace("recruiter:", "").strip()

        question_map[clean_q] = {
            "is_follow_up": False,
            "bucket_index": index,
            # "bucket_data": bucket,  # Store the full object for easy fetching
            "is_interview_end": False,
        }

    eval_msgs = [
        transcriptions[i + 1]["userMsg"].strip().lower()
        for i in range(len(transcriptions) - 1)
        if transcriptions[i].get("userName") == "Answer Evaluation"
    ]

    remaining_evals = [m for m in eval_msgs if m not in question_map]

    if not remaining_evals:
        print("Interview End not found")
        return question_map

    last_msg = remaining_evals.pop()
    question_map[last_msg] = {
        "is_follow_up": False,
        "bucket_index": -1,
        "bucket_data": None,
        "is_interview_end": True,
    }

    for msg in remaining_evals:
        for index, bucket in enumerate(history_buckets):
            if msg in bucket.get("conversation_detail", "").lower():
                question_map[msg] = {
                    "is_follow_up": True,
                    "bucket_index": index,
                    # "bucket_data": bucket,
                    "is_interview_end": False,
                }
                break

    return question_map


def format_interview_conversation(message, is_interviewee, chat_index):
    transcription_type = "candidate" if is_interviewee else "recruiter"
    return {
        transcription_type: message,
    }


def process_interview_data(
    client_data,
    save_dir="output",
):
    """
    Processes the interview data to add roles and classifications.
    """

    # with open(data_path, "r") as f:
    #     client_data = json.load(f)

    interview_data = client_data["chat"]
    history_buckets = client_data["interview_history_buckets"]
    interviewer_name = ""
    interviewee_name = ""
    # interviewee_name = client_data["intervieweeName"]

    follow_up_questions = {}
    interview_questions = []
    for index, bucket in enumerate(client_data["interview_history_buckets"]):
        follow_up = bucket.get("follow_up_question")
        question = {
            "id": index,
            "question": bucket.get("question_detail", {}).get("shortened_question"),
        }

        if follow_up:
            follow_up_questions[index] = follow_up["follow_up_question"]
            question["follow_up"] = follow_up["follow_up_question"]
        interview_questions.append(question)

    processed_data = []
    new_question_starters = get_new_question_starters(history_buckets, interview_data)

    interview_conversation_history = []
    chat_index = 0
    for turn in interview_data:
        # Create a copy to avoid modifying the original list of dicts
        processed_turn = turn.copy()
        processed_turn.pop("index", None)

        # Add the 'role' field
        userName = processed_turn.get("userName", "")
        if not userName:
            continue

        if userName not in INTERVIEWERS and userName not in [
            "Time Keeper",
            "Answer Evaluation",
        ]:
            if not interviewee_name:
                interviewee_name = userName
            processed_turn["role"] = "interviewee"
            interview_conversation_history.append(
                format_interview_conversation(
                    processed_turn.get("userMsg", ""),
                    True,
                    chat_index,
                )
            )
            chat_index += 1
        elif userName in INTERVIEWERS:
            if not interviewer_name:
                interviewer_name = userName
            processed_turn["role"] = "interviewer"
            interview_conversation_history.append(
                format_interview_conversation(
                    processed_turn.get("userMsg", ""),
                    False,
                    chat_index,
                )
            )
            chat_index += 1
        else:
            if userName == "Answer Evaluation":
                processed_turn["role"] = "interviewee"
                interview_conversation_history.append(
                    format_interview_conversation(
                        processed_turn.get("userMsg", ""),
                        True,
                        chat_index,
                    )
                )
                chat_index += 1
            else:
                continue

        processed_data.append(processed_turn)

        # If the turn was from the interviewer, add the classification
        if processed_turn["role"] == "interviewer":
            transcription = processed_turn["userMsg"].lower().strip()
            is_transition = transcription in new_question_starters
            classification = "Continuation"
            is_follow_up = False
            matched_question_index = -1

            if is_transition:
                matched_info = new_question_starters[transcription]
                if matched_info["is_interview_end"]:
                    classification = "Interview End"
                else:
                    classification = "New Question"
                    matched_question_index = matched_info["bucket_index"]
                    is_follow_up = matched_info["is_follow_up"]

            output = (classification, matched_question_index, is_follow_up)

            processed_data.append(
                {
                    "role": "system",
                    "task": "classification",
                    "input": interview_conversation_history[-4:],
                    "output": output,
                    "ground_truth": output,
                }
            )

            if classification == "New Question":
                interview_conversation_history = interview_conversation_history[-1:]

    final_interview_data = {
        "metadata": {
            "interviewee_name": interviewee_name,
            "interviewer_name": interviewer_name,
            "_id": client_data["_id"],
            "candidate_location": "US"
            if interviewer_name in US_TA_INTERVIEWERS
            else "Nepal",
            "verified": False,
            "skipped": False,
        },
        "interview_plan": interview_questions,
        "interview_history_buckets": history_buckets,
        "conversation": processed_data,
    }
    # save_dir = "output"

    # file_name = os.path.basename(data_path)
    # with open(os.path.join(save_dir, file_name), "w") as f:
    #     json.dump(final_interview_data, f)

    return final_interview_data


if __name__ == "__main__":
    # data_path = "data/old_ui_68e6107a0dea0df7fceda257/client_data_with_analysis.json"
    with open("data/valid_interviews.json", "r") as f:
        valid_interviews = json.load(f)

    processed_valid_interviews = []
    for interview in valid_interviews:
        processed_record = process_interview_data(interview)
        if processed_record["metadata"]["interviewee_name"] in [
            "Anish Sigdel",
            "Bijaya Pandey",
        ]:
            continue
        processed_valid_interviews.append(processed_record)
        # break

    with open("data/processed_valid_interviews.json", "w") as f:
        json.dump(processed_valid_interviews[::-1], f, indent=4)
