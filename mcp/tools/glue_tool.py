import boto3
from datetime import datetime
from mcp.base_tool import BaseTool

tool = BaseTool("glue")

def get_client(creds):
    return boto3.client(
        "glue",
        aws_access_key_id=creds["access_key"],
        aws_secret_access_key=creds["secret_key"],
        aws_session_token=creds.get("session_token")
    )

def _to_local(dt):
    if not dt:
        return "N/A"
    return dt.astimezone().strftime("%Y-%m-%d %H:%M:%S")

def handle_glue_query(query: str, creds: dict):
    glue = get_client(creds)
    q = query.lower()

    jobs = []
    paginator = glue.get_paginator("get_jobs")
    for page in paginator.paginate():
        jobs.extend(page["Jobs"])

    job_names = [j["Name"] for j in jobs]

    # 🟢 COUNT
    if "how many" in q or "count" in q:
        return tool.count(job_names)

    # 🔍 DETAIL (match job name in query)
    for name in job_names:
        if name.lower() in q:
            job = glue.get_job(JobName=name)["Job"]

            # Job config fields
            worker_type = job.get("WorkerType", "Standard")
            num_workers = job.get("NumberOfWorkers")
            max_capacity = job.get("MaxCapacity")
            glue_version = job.get("GlueVersion", "N/A")

            # Capacity (DPUs)
            capacity = num_workers if num_workers else max_capacity

            # Get last run
            runs = glue.get_job_runs(JobName=name, MaxResults=1)["JobRuns"]
            if runs:
                last_run = runs[0]
                end_time = _to_local(last_run.get("CompletedOn"))
                started = last_run.get("StartedOn")
                completed = last_run.get("CompletedOn")

                if started and completed:
                    duration = str(completed - started)
                else:
                    duration = "N/A"
            else:
                end_time = "N/A"
                duration = "N/A"

            return tool.detail({
                "Name": job["Name"],
                "GlueVersion": glue_version,
                "WorkerType": worker_type,
                "Capacity (DPUs)": capacity,
                "End time (Local)": end_time,
                "Duration": duration
            })

    # 🔵 LIST
    if "list" in q or "show" in q:
        return tool.list_items(job_names)

    return tool.not_found()
