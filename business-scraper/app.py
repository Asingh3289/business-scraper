import streamlit as st
import pandas as pd
import traceback

from scraper import search_businesses
from dotenv import load_dotenv
from apify_client import ApifyClient
from data_processor import clean_business_data, filter_businesses

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Business Scraper",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==================================================
# 2. CUSTOM CSS
# ==================================================

st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: var(--background-color);
    color: var(--text-color);
}

/* Page width and top margin */
.block-container {
    max-width: 1500px;
    width: 94%;
    padding-top: 2.5rem;
    padding-bottom: 2rem;
}

/* Navigation bar */
.navbar {
    background-color: var(--secondary-background-color);
    border: 1px solid var(--border-color, #E2E8F0);
    border-radius: 12px;
    padding: 12px 18px;
    margin-bottom: 28px;
}

/* Brand icon */
.logo-box {
    width: 46px;
    height: 46px;
    background-color: #2563EB;
    border-radius: 10px;
    display: flex;
    justify-content: center;
    align-items: center;
    color: white;
    font-size: 25px;
}

/* Brand name */
.brand-name {
    font-size: 18px;
    font-weight: 700;
    color: var(--text-color);
    margin-bottom: 2px;
}

.brand-subtitle {
    font-size: 12px;
    color: var(--text-color);
    opacity: 0.65;
}

/* Status */
.status-text {
    color: #16A36A;
    font-size: 13px;
    font-weight: 500;
    text-align: right;
    white-space: nowrap;
}

/* Introduction */
.eyebrow {
    color: #2563EB;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
}

.hero-title {
    font-size: 28px;
    font-weight: 750;
    line-height: 1.3;
    color: var(--text-color);
    margin-top: 7px;
}

.hero-description {
    font-size: 13px;
    color: var(--text-color);
    opacity: 0.7;
    margin-top: 5px;
    margin-bottom: 22px;
}

/* Search section */
.section-title {
    font-size: 17px;
    font-weight: 700;
    color: var(--text-color);
}

.section-description {
    font-size: 12px;
    color: var(--text-color);
    opacity: 0.7;
}

/* Search form */
.stTextInput label,
.stNumberInput label,
.stSelectbox label {
    font-size: 12px;
    font-weight: 600;
}

/* Input fields */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    border-radius: 7px;
}

/* Primary button */
.stButton > button[kind="primary"] {
    background-color: #2563EB;
    color: white;
    border: 1px solid #2563EB;
    border-radius: 7px;
    font-weight: 600;
    min-height: 42px;
}

.stButton > button[kind="primary"]:hover {
    background-color: #1D4ED8;
    border-color: #1D4ED8;
}

/* Metric cards */
.metric-card {
    background-color: var(--secondary-background-color);
    border: 1px solid var(--border-color, #E2E8F0);
    border-radius: 10px;
    padding: 15px;
    min-height: 85px;
}

.metric-value {
    font-size: 25px;
    font-weight: 750;
    color: var(--text-color);
}

.metric-label {
    font-size: 11px;
    color: var(--text-color);
    opacity: 0.7;
}

/* Results */
.results-heading {
    font-size: 19px;
    font-weight: 700;
}

.empty-state {
    background-color: var(--secondary-background-color);
    border: 1px solid var(--border-color, #E2E8F0);
    border-radius: 10px;
    padding: 45px 15px;
    text-align: center;
}

.empty-icon {
    font-size: 40px;
}

.empty-title {
    font-size: 17px;
    font-weight: 700;
}

.empty-description {
    font-size: 12px;
    opacity: 0.7;
    line-height: 1.8;
}

/* Footer */
.footer {
    border-top: 1px solid var(--border-color, #E2E8F0);
    padding-top: 15px;
    margin-top: 30px;
    font-size: 11px;
    opacity: 0.65;
}

/* Mobile responsiveness */
@media (max-width: 650px) {
    .block-container {
        width: 95%;
        padding-top: 1.5rem;
    }

    .hero-title {
        font-size: 22px;
    }

    .brand-name {
        font-size: 15px;
    }

    .status-text {
        font-size: 10px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. SESSION STATE
# ==================================================

business_columns = [
    "Business Name",
    "Category",
    "Address",
    "Phone Number",
    "Website",
    "Rating",
    "Reviews",
    "Google Maps URL"
]

if "businesses" not in st.session_state:
    st.session_state.businesses = pd.DataFrame(
        columns=business_columns
    )
else:
    st.session_state.businesses = (
        st.session_state.businesses.reindex(
            columns=business_columns
        )
    )


# ==================================================
# 4. NAVIGATION BAR
# ==================================================

with st.container(border=True):

    st.markdown('<div class="navbar">', unsafe_allow_html=True)

    nav_left, nav_right = st.columns(
        [4, 1],
        vertical_alignment="center"
    )

    with nav_left:

        icon_col, brand_col = st.columns(
            [0.55, 5],
            vertical_alignment="center"
        )

        with icon_col:
            st.markdown(
                """
                <div class="logo-box">
                    ⌕
                </div>
                """,
                unsafe_allow_html=True
            )

        with brand_col:
            st.markdown(
                """
                <div class="brand-name">
                    Business Scraper
                </div>
                <div class="brand-subtitle">
                    Business Information Finder
                </div>
                """,
                unsafe_allow_html=True
            )

    with nav_right:
        st.markdown(
            """
            <div class="status-text">
                ● Ready to search
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown('</div>', unsafe_allow_html=True)


# ==================================================
# 5. INTRODUCTION
# ==================================================

st.markdown("""
<div class="eyebrow">
    DISCOVER. CONNECT. GROW.
</div>

<div class="hero-title">
    Your next opportunity starts here.
</div>

<div class="hero-description">
    Find the right businesses. Build meaningful connections.
</div>
""", unsafe_allow_html=True)


# ==================================================
# 6. SEARCH CONFIGURATION
# ==================================================

with st.container(border=True):

    st.markdown(
        '<div class="section-title">🔍 Find Businesses</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="section-description">
            Discover businesses based on keywords, location
            and your preferred criteria.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # Keyword and location
    col1, col2 = st.columns(2)

    with col1:
        keyword = st.text_input(
            "Business Keyword",
            placeholder="e.g. Hotels, Restaurants, Marketing Agencies"
        )

    with col2:
        location = st.text_input(
            "Location",
            placeholder="e.g. Toronto, Ontario, Canada"
        )

    # Search parameters
    col3, col4, col5 = st.columns([1.1, 0.85, 0.85])

    with col3:
        category = st.selectbox(
            "Business Category",
            [
                "All Categories",
                "Hotels & Accommodation",
                "Restaurants",
                "Marketing Agencies",
                "IT Companies",
                "Retail Stores",
                "Other"
            ]
        )

    with col4:
        result_count = st.number_input(
            "Maximum Results",
            min_value=1,
            max_value=100,
            value=25,
            step=5
        )

    with col5:
        search_radius = st.number_input(
            "Search Radius (KM)",
            min_value=1,
            max_value=100,
            value=10
        )

    st.divider()

    # Additional filters
    st.markdown("**⚙️ Additional Filters**")

    filter1, filter2 = st.columns(2)

    with filter1:
        website_required = st.checkbox(
            "Only businesses with websites"
        )

    with filter2:
        phone_required = st.checkbox(
            "Only businesses with phone numbers"
        )

    st.divider()

    # Search button
    left, right = st.columns([2, 1])

    with left:
        st.caption("ⓘ A focused search. Better opportunities.")

    with right:
        search_clicked = st.button(
            "🔍 Search Businesses →",
            type="primary",
            use_container_width=True
        )


# ==================================================
# 7. SEARCH VALIDATION AND EXECUTION
# ==================================================

if search_clicked:

    if not keyword.strip():
        st.warning("Please enter a business keyword.")

    elif not location.strip():
        st.warning("Please enter a location.")

    else:

        try:
            with st.spinner(
                f"Searching for {keyword} in {location}..."
            ):

                # Call the Apify scraper
                results = search_businesses(
                    keyword=keyword.strip(),
                    location=location.strip(),
                    max_results=int(result_count),
                    website_required=website_required,
                    phone_required=phone_required
                )

                # Convert results to DataFrame
                businesses_df = pd.DataFrame(results)

                # Ensure all expected columns exist
                businesses_df = businesses_df.reindex(
                    columns=business_columns
                )

                # Apply category filtering
                if not businesses_df.empty:

                    category_keywords = {
                        "Hotels & Accommodation": [
                            "hotel",
                            "motel",
                            "bed & breakfast",
                            "guest house",
                            "extended stay",
                            "accommodation"
                        ],
                        "Restaurants": [
                            "restaurant",
                            "food",
                            "cafe",
                            "diner"
                        ],
                        "Marketing Agencies": [
                            "marketing",
                            "advertising",
                            "digital agency"
                        ],
                        "IT Companies": [
                            "information technology",
                            "software company",
                            "computer consultant",
                            "IT"
                        ],
                        "Retail Stores": [
                            "retail",
                            "store",
                            "shop"
                        ]
                    }

                    if category != "All Categories":

                        category_series = (
                            businesses_df["Category"]
                            .fillna("")
                            .str.lower()
                        )

                        if category == "Other":

                            known_keywords = [
                                word
                                for words in category_keywords.values()
                                for word in words
                            ]

                            mask = ~category_series.apply(
                                lambda value: any(
                                    word in value
                                    for word in known_keywords
                                )
                            )

                        else:

                            keywords = category_keywords.get(
                                category, []
                            )

                            mask = category_series.apply(
                                lambda value: any(
                                    word in value
                                    for word in keywords
                                )
                            )

                        businesses_df = businesses_df[mask]

                # Store results in session state
                st.session_state.businesses = (
                    businesses_df.reset_index(drop=True)
                )

                if businesses_df.empty:

                    st.warning(
                        "No businesses matched your search criteria. "
                        "Try different keywords or filters."
                    )

                else:

                    st.success(
                        f"Successfully found "
                        f"{len(businesses_df)} businesses!"
                    )

        except Exception as error:

            st.error(f"Search failed: {error}")
            with st.expander("View debugging details"):
                st.code(
                    traceback.format_exc(),
                    language="text"
                )

# ==================================================
# 8. SEARCH RESULTS STATISTICS
# ==================================================

businesses = st.session_state.businesses

total_count = len(businesses)

website_count = (
    businesses["Website"]
    .fillna("")
    .astype(str)
    .str.strip()
    .ne("")
    .sum()
)

phone_count = (
    businesses["Phone Number"]
    .fillna("")
    .astype(str)
    .str.strip()
    .ne("")
    .sum()
)


heading_col, count_col = st.columns([5, 0.4])

with heading_col:
    st.markdown("### Search Results")

with count_col:
    st.markdown(
        f"""
        <div style="
            background:#E8F0FF;
            color:#2563EB;
            border-radius:5px;
            padding:4px 10px;
            text-align:center;
            font-size:12px;
            font-weight:600;
            margin-top:10px;
        ">
            {total_count}
        </div>
        """,
        unsafe_allow_html=True
    )

st.caption("Your next business connection is just a search away.")

st.markdown("")


# ==================================================
# 9. STATISTICS CARDS
# ==================================================

m1, m2, m3 = st.columns(3)

with m1:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{total_count:02d}</div>
            <div class="metric-label">Total businesses found</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with m2:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{website_count:02d}</div>
            <div class="metric-label">With websites</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with m3:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{phone_count:02d}</div>
            <div class="metric-label">With phone numbers</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==================================================
# 10. BUSINESS RESULTS
# ==================================================

st.markdown("")

if not businesses.empty:

    search_col, category_col = st.columns([2, 1])

    with search_col:
        result_search = st.text_input(
            "Search within results",
            placeholder="Search business name or address...",
            label_visibility="collapsed"
        )

    with category_col:

        categories = ["All Categories"] + sorted(
            businesses["Category"].dropna().unique().tolist()
        )

        result_filter = st.selectbox(
            "Filter category",
            categories,
            label_visibility="collapsed"
        )

    filtered_businesses = businesses.copy()

    # Search within the returned results
    if result_search:

        search_mask = filtered_businesses.astype(str).apply(
            lambda column: column.str.contains(
                result_search,
                case=False,
                na=False,
                regex=False
            )
        ).any(axis=1)

        filtered_businesses = filtered_businesses[search_mask]

    # Filter by exact returned category
    if result_filter != "All Categories":

        filtered_businesses = filtered_businesses[
            filtered_businesses["Category"] == result_filter
        ]

    # Display business results
    st.dataframe(
        filtered_businesses,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Business Name": st.column_config.TextColumn(
                "Business Name",
                width="medium"
            ),
            "Category": st.column_config.TextColumn(
                "Category",
                width="medium"
            ),
            "Address": st.column_config.TextColumn(
                "Address",
                width="large"
            ),
            "Phone Number": st.column_config.TextColumn(
                "Phone Number"
            ),
            "Website": st.column_config.LinkColumn(
                "Website",
                display_text="Open Website"
            ),
            "Rating": st.column_config.NumberColumn(
                "Rating",
                format="%.1f ⭐"
            ),
            "Reviews": st.column_config.NumberColumn(
                "Reviews",
                format="%d"
            ),
            "Google Maps URL": st.column_config.LinkColumn(
                "Google Maps",
                display_text="View on Maps"
            )
        }
    )

    # CSV export
    csv_data = filtered_businesses.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇ Export CSV",
        data=csv_data,
        file_name="business_results.csv",
        mime="text/csv"
    )

else:

    # Empty results state
    with st.container(border=True):

        st.html("""
            <div style="
                text-align: center;
                padding: 35px 15px;
            ">
                <div style="font-size: 42px; margin-bottom: 12px;">
                    🔎
                </div>

                <div style="
                    font-size: 18px;
                    font-weight: 700;
                    margin-bottom: 10px;
                ">
                    A world of businesses. One simple search.
                </div>

                <div style="
                    font-size: 13px;
                    opacity: 0.7;
                    line-height: 1.8;
                ">
                    Enter a keyword and location above to discover businesses.
                    <br>
                    Your results will appear here, ready to explore.
                </div>
            </div>
        """)

    st.caption(
        "ⓘ Search for businesses to discover and explore live results."
    )


# ==================================================
# 11. FOOTER
# ==================================================

st.markdown("---")

footer_left, footer_right = st.columns(2)

with footer_left:
    st.caption("© 2026 Business Scraper")

with footer_right:
    st.markdown(
        """
        <div style="text-align:right; font-size:11px; opacity:0.65;">
            Built for discovery. Designed for simplicity.
        </div>
        """,
        unsafe_allow_html=True
    )
