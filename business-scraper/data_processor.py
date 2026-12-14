
import re
import pandas as pd


def clean_business_data(businesses):
    """
    Clean and validate business records returned by the scraper.

    Parameters:
        businesses: List of business dictionaries or a Pandas DataFrame.

    Returns:
        A cleaned Pandas DataFrame.
    """

    # Convert input into a DataFrame
    if isinstance(businesses, pd.DataFrame):
        df = businesses.copy()
    else:
        df = pd.DataFrame(businesses)

    if df.empty:
        return df

    # Expected columns
    expected_columns = [
        "Business Name",
        "Category",
        "Address",
        "Phone Number",
        "Website",
        "Rating",
        "Reviews",
        "Google Maps URL"
    ]

    # Add any missing columns
    for column in expected_columns:
        if column not in df.columns:
            df[column] = None

    # Keep only the expected columns
    df = df[expected_columns].copy()

    # Clean text fields
    text_columns = [
        "Business Name",
        "Category",
        "Address",
        "Phone Number",
        "Website",
        "Google Maps URL"
    ]

    for column in text_columns:
        df[column] = df[column].apply(clean_text)

    # Remove records without a business name or address
    df = df[
        df["Business Name"].notna()
        & df["Address"].notna()
    ].copy()

    # Clean phone numbers
    df["Phone Number"] = df["Phone Number"].apply(clean_phone)

    # Clean website URLs
    df["Website"] = df["Website"].apply(clean_website)

    # Convert ratings into numeric values
    df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")

    # Remove invalid ratings
    df.loc[
        (df["Rating"] < 0) | (df["Rating"] > 5),
        "Rating"
    ] = None

    # Convert review counts into integers
    df["Reviews"] = pd.to_numeric(df["Reviews"], errors="coerce")
    df["Reviews"] = df["Reviews"].where(df["Reviews"] >= 0)

    # Remove duplicate businesses using name and address
    df["_duplicate_key"] = (
        df["Business Name"].str.lower().str.strip()
        + "|"
        + df["Address"].str.lower().str.strip()
    )

    df = df.drop_duplicates(subset="_duplicate_key", keep="first")
    df = df.drop(columns=["_duplicate_key"])

    # Reset row numbering
    df = df.reset_index(drop=True)

    return df


def clean_text(value):
    """Remove unnecessary spaces and invalid text values."""

    if pd.isna(value):
        return None

    value = str(value).strip()

    if value.lower() in ["", "none", "null", "nan", "n/a"]:
        return None

    return value


def clean_phone(phone):
    """Remove invalid phone values and normalize spacing."""

    phone = clean_text(phone)

    if phone is None:
        return None

    digits = re.sub(r"\D", "", phone)

    # Reject phone numbers that are too short or too long
    if len(digits) < 7 or len(digits) > 15:
        return None

    return phone


def clean_website(website):
    """Validate and standardize website URLs."""

    website = clean_text(website)

    if website is None:
        return None

    website = website.rstrip(".,;")

    # Add HTTPS if no protocol is provided
    if not website.startswith(("http://", "https://")):
        website = "https://" + website

    # Basic URL validation
    if not re.match(r"^https?://[^\s.]+\.[^\s]+$", website):
        return None

    return website


def filter_businesses(
    df,
    category=None,
    phone_required=False,
    website_required=False
):
    """
    Apply optional category, phone and website filters.
    """

    filtered_df = df.copy()

    if category and category.lower() != "all categories":
        keyword = category.lower().replace("& accommodation", "").strip()

        filtered_df = filtered_df[
            filtered_df["Category"].str.contains(
                keyword,
                case=False,
                na=False
            )
        ]

    if phone_required:
        filtered_df = filtered_df[
            filtered_df["Phone Number"].notna()
        ]

    if website_required:
        filtered_df = filtered_df[
            filtered_df["Website"].notna()
        ]

    return filtered_df.reset_index(drop=True)
