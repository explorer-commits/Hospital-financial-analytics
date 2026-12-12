
import streamlit as st
from ddgs import DDGS


def search_hospital(query, max_results=5):
    """Search the web and return available hospital information."""
    try:
        with DDGS() as ddgs:
            results = list(
                ddgs.text(query, max_results=max_results)
            )
        return results
    except Exception as e:
        st.error(f"Search error: {e}")
        return []


def display_results(title, query):
    st.subheader(title)

    results = search_hospital(query)

    if not results:
        st.info("No information found for this category.")
        return

    for result in results:
        with st.container(border=True):
            st.markdown(f"**{result.get('title', 'No title')}**")
            st.write(result.get("body", "No description available."))

            url = result.get("href")
            if url:
                st.markdown(f"[View original source]({url})")


def render_hospital_search():

    st.title("🏥 Hospital Intelligence")
    st.write(
        "Search for a hospital to explore its financial "
        "information, services, and publicly available reports."
    )

    hospital_name = st.text_input(
        "Enter Hospital Name",
        placeholder="Example: Apollo Hospitals, Fortis Hospital..."
    )

    search_button = st.button(
        "Search Hospital",
        use_container_width=True
    )

    if search_button:

        if not hospital_name.strip():
            st.warning("Please enter a hospital name.")

        else:
            st.session_state["searched_hospital"] = hospital_name.strip()

    if "searched_hospital" in st.session_state:

        hospital = st.session_state["searched_hospital"]

        st.divider()
        st.header(f"Search Results: {hospital}")

        # Hospital overview
        display_results(
            "1. Hospital Overview",
            f"{hospital} overview location history India"
        )

        # Revenue
        display_results(
            "2. Revenue and Financial Performance",
            f"{hospital} revenue annual financial results"
        )

        # Expenses
        display_results(
            "3. Expenses and Operating Costs",
            f"{hospital} annual report operating expenses employee costs"
        )

        # Profit
        display_results(
            "4. Profit and Loss",
            f"{hospital} net profit loss EBITDA financial results"
        )

        # Annual reports
        display_results(
            "5. Annual Reports",
            f"{hospital} official annual report PDF"
        )

        # Services
        display_results(
            "6. Services and Specialities",
            f"{hospital} medical services departments specialities"
        )

        st.divider()

        st.caption(
            "Note: Results are collected from publicly available web pages. "
            "Financial figures may not be available for every hospital. "
            "Check the original annual reports for verified revenue, "
            "expenses and profit. Search results are not independently "
            "verified financial data."
        )
