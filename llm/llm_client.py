import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.2,
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1"
)

router_prompt = ChatPromptTemplate.from_template("""
You are a STRICT router for an AWS system.

Rules:
- is_aws = true ONLY if the query is about AWS services like:
  EC2, S3, Glue, Secrets Manager, IAM, ELB, Auto Scaling, RDS, Lambda
- If query mentions:
  GCP, Azure, dataset names, table names, unknown names → is_aws = false
- detail intent only applies to AWS resources

Decide:
1. Is this query about AWS? (true/false)
2. Does it need live AWS data? (true/false)
3. What is the intent?

Intent must be one of:
- count
- list
- summary
- detail

Return ONLY JSON:
{{
  "is_aws": true/false,
  "needs_live_data": true/false,
  "intent": "count|list|summary|detail"
}}

Query: {query}
""")


parser = JsonOutputParser()
router_chain = router_prompt | llm | parser


def classify_query_llm(query: str) -> dict:
    return router_chain.invoke({"query": query})


def answer_query_llm(query: str) -> str:
    return llm.invoke(query).content
