
from data_processor import clean_business_data, filter_businesses

# Sample business records
businesses = [
    {
        "Business Name": "Holiday Inn Express",
        "Category": "Hotel",
        "Address": "50 Estate Dr, Scarborough, ON",
        "Phone Number": "+1 416-439-9666",
        "Website": "https://example.com",
        "Rating": 3.8,
        "Reviews": 150
    },
    {
        "Business Name": "Cat House",
        "Category": "Pet sitter",
        "Address": "29 Delburn Dr, Scarborough, ON",
        "Phone Number": None,
        "Website": None,
        "Rating": 4,
        "Reviews": 20
    },
    {
        "Business Name": "Holiday Inn Express",
        "Category": "Hotel",
        "Address": "50 Estate Dr, Scarborough, ON",
        "Phone Number": "+1 416-439-9666",
        "Website": "https://example.com",
        "Rating": 3.8,
        "Reviews": 150
    }
]

# Clean the records
cleaned_data = clean_business_data(businesses)

print("\nCLEANED BUSINESS DATA")
print(cleaned_data.to_string(index=False))

# Test category filtering
hotels = filter_businesses(cleaned_data, category="Hotel")

print("\nHOTEL RESULTS")
print(hotels[["Business Name", "Category"]].to_string(index=False))

# Test website filtering
with_website = filter_businesses(
    cleaned_data,
    website_required=True
)

print("\nBUSINESSES WITH WEBSITES:", len(with_website))

print("\nTEST COMPLETED")
