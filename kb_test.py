import boto3, os

ar = boto3.client("bedrock-agent-runtime")
query = "checkout returning 500s right after a release"
r = ar.retrieve(knowledgeBaseId=os.environ["KB_ID"],
                retrievalQuery={"text": query},
                retrievalConfiguration={"managedSearchConfiguration": {"numberOfResults": 3}})
print("QUERY:", query)
for x in r["retrievalResults"]:
    loc = x.get("location", {})
    uri = loc.get("s3Location", {}).get("uri") or str(loc)
    print(round(x.get("score", 0), 3), uri.split("/")[-1])
    print("   ", x["content"]["text"][:160].replace("\n", " "), "\n")
