
from src.tools.jsearch import JSearchClient


client = JSearchClient()

query = "Data Analyst jobs in Bangalore"

first = client.search(
    query=query,
    country="in",
)

print("Page 1 postings:", len(first["postings"]))
print("Cursor available:", bool(first["cursor"]))
print("Warnings:", first["warnings"])

if first["postings"]:
    posting = first["postings"][0]

    print("\nNormalized posting:")
    print(
        posting.model_dump_json(
            indent=2,
            exclude={"description"},
        )
    )

if first["cursor"]:
    second = client.search(
        query=query,
        country="in",
        cursor=first["cursor"],
    )

    first_ids = {
        job.id for job in first["postings"]
    }

    second_ids = {
        job.id for job in second["postings"]
    }

    print("\nPage 2 postings:", len(second_ids))
    print("Overlapping postings:", len(first_ids & second_ids))
    print("Unique postings:", len(first_ids | second_ids))

print("\nJSearch client test completed.")
