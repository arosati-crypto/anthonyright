"""
Name:       [Anthony Rosati]
CS230:      Section 2
Data:       Blue Bikes Boston – Trips from September 2020
URL:        [Add Streamlit Cloud link here if I publish it]

Description:
    This program explores Blue Bikes Boston trip data from September 2020.
    It shows the distribution of trip durations, which start stations have
    the longest average trips, and how trip durations differ between
    Subscribers and Customers.

References:
    Claude AI.
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import pydeck as pdk
from datetime import date


# Load the CSV and add a duration column in minutes [FUNC2P] [COLUMNS]
def load_data(filepath=None, max_minutes=180):  # [FUNC2P] – two parameters, one has a default value
    df = pd.read_csv(
    "https://docs.google.com/spreadsheets/d/1qSJCH2IVb3xd52RqAB_LJoeiNO5P1_yujOyZOA9F8vc/export?format=csv&gid=1882337333"
)
    df["duration_min"] = df["tripduration"] / 60
    df["date"] = pd.to_datetime(df["starttime"]).dt.date
    df = df[df["duration_min"] <= max_minutes]
    return df


# Return the mean and median duration for a given dataframe [FUNCRETURN2]
def get_mean_median(data):  # [FUNCRETURN2] – returns two values
    mean = data["duration_min"].mean()
    median = data["duration_min"].median()
    return mean, median


def main():

    # ── load data ──────────────────────────────────────────────────────────────
    df = load_data("202009-bluebikes-tripdata.csv")

    # ── page setup ─────────────────────────────────────────────────────────────
    st.set_page_config(page_title="Blue Bikes Boston", page_icon="🚲", layout="wide")
    st.title("🚲 Blue Bikes Boston – September 2020")
    st.write("Explore trip duration patterns across the city using the filters on the left.")

    # ── sidebar filters ────────────────────────────────────────────────────────  [ST3]
    st.sidebar.title("Filters")
    user_type  = st.sidebar.selectbox("User Type", ["All", "Subscriber", "Customer"])  # [ST1]
    max_dur    = st.sidebar.slider("Max Trip Duration (minutes)", 5, 180, 90)          # [ST2]
    date_range = st.sidebar.slider("Day of September", 1, 30, (1, 30))
    top_n      = st.sidebar.slider("Number of Top Stations", 5, 25, 15, step=5)
    search     = st.sidebar.text_input("Search for a Station", placeholder="e.g. MIT, Boylston")

    # ── filter the data ────────────────────────────────────────────────────────
    start_day = date(2020, 9, date_range[0])
    end_day   = date(2020, 9, date_range[1])

    filtered = df[df["duration_min"] <= max_dur]                                          # [FILTER1]
    filtered = filtered[(filtered["date"] >= start_day) & (filtered["date"] <= end_day)]  # [FILTER2]
    if user_type != "All":
        filtered = filtered[filtered["usertype"] == user_type]

    # ── summary metriics ────────────────────────────────────────────────────────
    mean_dur, median_dur = get_mean_median(filtered)  # [FUNCCALL2] – first call

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Trips", f"{len(filtered):,}")
    col2.metric("Mean Duration", f"{mean_dur:.1f} min")
    col3.metric("Median Duration", f"{median_dur:.1f} min")
    st.divider()

    # ── station search ─────────────────────────────────────────────────────────
    if search:
        st.subheader(f"Search Results: '{search}'")

        # lambda to check if the search term is in a station name [LAMBDA]
        match = lambda name: search.lower() in name.lower()  # [LAMBDA]

        # list comprehension to collect all matching station names [LISTCOMP]
        matches = [s for s in filtered["start station name"].unique() if match(s)]  # [LISTCOMP]

        if not matches:
            st.warning("No stations found.")
        else:
            # build a results dictionary, then loop through it to get mean and median [ITERLOOP]----  [DICTMETHOD]
            results = {}
            for station in matches:  # [ITERLOOP] – loop through matching station names
                sdf = filtered[filtered["start station name"] == station] ### Make mini table only trips started from station
                m, med = get_mean_median(sdf)  # [FUNCCALL2] – second call
                results[station] = {"Trips": len(sdf), "Mean (min)": round(m, 1), "Median (min)": round(med, 1)}

            # [DICTMETHOD] – .keys() to count matches, .items() to build the display table
            st.write(f"Found {len(results.keys())} matching station(s).")  # [DICTMETHOD] .keys()
            rows = []
            for station, stats in results.items():  #loops thru dictionary giving key (station) and value (stats)                        # [DICTMETHOD] .items()
                rows.append({"Station": station, **stats})
            st.dataframe(pd.DataFrame(rows), use_container_width=True)
        st.divider()

    # ── histogram ───────────────────────────── # See Section 1 of accompanying document
    st.subheader("Trip Duration Distribution")
    bins = [i * 5 for i in range(37)]

    fig1, ax1 = plt.subplots()
    ax1.hist(filtered["duration_min"], bins=bins, color="steelblue")  # [CHART1]
    ax1.axvline(mean_dur,   color="red",    label=f"Mean: {mean_dur:.1f} min")
    ax1.axvline(median_dur, color="orange", label=f"Median: {median_dur:.1f} min")
    ax1.set_xlabel("Duration (minutes)")
    ax1.set_ylabel("Number of Trips")
    ax1.set_title(f"Trip Durations – {user_type}")
    ax1.legend()
    st.pyplot(fig1)
    st.divider()

    # ── top stations bar chart ───────────────────────────── # See section 2 of accompanying document
    st.subheader(f"Top {top_n} Start Stations by Average Trip Duration")

    station_avg = filtered.groupby("start station name")["duration_min"].mean().reset_index()  # [PIVOTTABLE]
    station_avg.columns = ["Station", "Avg Duration (min)"]
    station_avg = station_avg.sort_values("Avg Duration (min)", ascending=False)               # [SORT]
    top_df = station_avg.head(top_n)

    max_val = top_df["Avg Duration (min)"].max()  # [MAXMIN]

    # color the longest bar red, everything else steelblue
    colors = []
    for _, row in top_df.iterrows():
        if row["Avg Duration (min)"] == max_val:
            colors.append("red")
        else:
            colors.append("steelblue")

    fig2, ax2 = plt.subplots()
    ax2.barh(top_df["Station"], top_df["Avg Duration (min)"], color=colors)  # [CHART2]
    ax2.invert_yaxis()
    ax2.set_xlabel("Average Duration (minutes)")
    ax2.set_title(f"Top {top_n} Stations – {user_type}")
    st.pyplot(fig2)
    st.divider()

    # ── subscriber vs customer comparison ────────────────────── 
    st.subheader("Subscribers vs Customers")

    sub_df  = filtered[filtered["usertype"] == "Subscriber"]
    cust_df = filtered[filtered["usertype"] == "Customer"]

    rounder = lambda x: round(x, 1)  # [LAMBDA] – second lambda used for rounding

    summary_rows = [
        {"User Type": "Subscriber", "Trips": len(sub_df),  "Mean (min)": rounder(sub_df["duration_min"].mean()),  "Median (min)": rounder(sub_df["duration_min"].median())},
        {"User Type": "Customer",   "Trips": len(cust_df), "Mean (min)": rounder(cust_df["duration_min"].mean()), "Median (min)": rounder(cust_df["duration_min"].median())},
    ]
    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True)

    # side-by-side histograms for each user type  # See section 3 of accompanying document
    fig3, (ax_l, ax_r) = plt.subplots(1, 2, sharey=True)
    ax_l.hist(sub_df["duration_min"],  bins=bins, color="green")
    ax_l.set_title("Subscribers")
    ax_l.set_xlabel("Duration (minutes)")
    ax_l.set_ylabel("Number of Trips")
    ax_r.hist(cust_df["duration_min"], bins=bins, color="orange")
    ax_r.set_title("Customers")
    ax_r.set_xlabel("Duration (minutes)")
    fig3.suptitle("Trip Duration by User Type")
    st.pyplot(fig3)
    st.divider()

    # ── map ─────────────────────────────────────────────────See section 5 of accompanying document
    st.subheader("Map – Start Stations by Average Trip Duration")
    st.write("Larger dots = longer average trips. Hover for details.")

    map_data = filtered.groupby("start station name").agg(
        avg_duration=("duration_min", "mean"),
        lat=("start station latitude", "mean"),
        lon=("start station longitude", "mean"),
        trip_count=("duration_min", "count")
    ).reset_index()
    map_data["radius"] = map_data["avg_duration"] * 8

    layer   = pdk.Layer("ScatterplotLayer", data=map_data,  # [MAP]    
                        get_position=["lon", "lat"],
                        get_radius="radius",
                        get_fill_color=[230, 57, 70, 180],
                        pickable=True)
    view    = pdk.ViewState(latitude=map_data["lat"].mean(), longitude=map_data["lon"].mean(), zoom=12)
    tooltip = {"html": "<b>{start station name}</b><br/>Avg: {Avg_duration:.1f} min<br/>Trips: {trip_count}"}
    st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view, tooltip=tooltip))

    st.caption("Blue Bikes Boston · September 2020")


if __name__ == "__main__":
    main()


    ## Run command paste ---    python -m streamlit run app.py
