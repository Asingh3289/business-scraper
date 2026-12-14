import os
from dotenv import load_dotenv
from apify_client import ApifyClient

load_dotenv()

client = ApifyClient(os.getenv("APIFY_API_TOKEN"))

# Retrieve the existing Apify run
run_id = "WbjqeCOAFp4Gl2AcJ"

run = client.run(run_id).get()

print("Run status:", run.get("status"))

dataset_id = run.get("defaultDatasetId")

if dataset_id:
    results = client.dataset(dataset_id).list_items().items

    print("\nBusinesses retrieved:", len(results))

    for index, item in enumerate(results, start=1):
        print(f"\nBusiness {index}")
        print("Name:", item.get("title"))
        print("Category:", item.get("categoryName"))
        print("Address:", item.get("address"))
        print("Phone:", item.get("phone"))
        print("Website:", item.get("website"))
        print("Rating:", item.get("totalScore"))
else:
    print("No dataset available.")
