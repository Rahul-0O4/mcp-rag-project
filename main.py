from agent.orchestrator import run_agent

q = input("Enter query: ")
services = ["s3"]
print(run_agent(q, services))