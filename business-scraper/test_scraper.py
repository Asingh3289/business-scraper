
from scraper import search_businesses

businesses = search_businesses(
    keyword="Hotels",
    location="Toronto, Ontario, Canada",
    max_results=5
)

print("\nFINAL CLEANED RESULTS")
print("Total businesses:", len(businesses))

for index, business in enumerate(businesses, start=1):
    print(f"\nBusiness {index}")

    for key, value in business.items():
        print(f"{key}: {value}")
