import streamlit as st
import pandas as pd
import folium
import matplotlib.pyplot as plt
from streamlit_folium import st_folium
from folium.plugins import HeatMap

st.title("🚔 Crime Hotspot Mapping System")

# ---------------- FILE UPLOAD ----------------
uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

if uploaded_file is None:
    st.warning("Upload a CSV file")
    st.stop()

# ---------------- LOAD DATA ----------------
data = pd.read_csv(uploaded_file)

data.columns = data.columns.str.strip().str.lower()

required = ['time', 'lat', 'lon', 'crime_type', 'location']
if not set(required).issubset(data.columns):
    st.error(f"Missing columns: {required}")
    st.stop()

for col in ['time', 'crime_type', 'location']:
    data[col] = data[col].astype(str).str.strip().str.lower()

data['lat'] = pd.to_numeric(data['lat'], errors='coerce')
data['lon'] = pd.to_numeric(data['lon'], errors='coerce')
data = data.dropna()

# ---------------- FILTER ----------------
st.subheader("📅 Filters")

time_list = sorted(data['time'].unique())
crime_list = sorted(data['crime_type'].unique())

t = st.selectbox("Time", time_list, key="t1")
c = st.selectbox("Crime", crime_list, key="c1")

filtered = data[(data['time'] == t) & (data['crime_type'] == c)]

st.write(filtered)

# ---------------- MAP ----------------
st.subheader("🗺️ Map")

m = folium.Map(location=[13.08, 80.27], zoom_start=10)

color = {"theft": "red", "robbery": "orange", "assault": "green"}

for _, r in filtered.iterrows():
    folium.CircleMarker(
        [r['lat'], r['lon']],
        radius=8,
        color=color.get(r['crime_type'], "blue"),
        fill=True,
        popup=r['location']
    ).add_to(m)

if not filtered.empty:
    HeatMap(filtered[['lat', 'lon']].values.tolist()).add_to(m)

st_folium(m)

# ---------------- ANALYSIS ----------------
st.subheader("📊 Analysis")

count = data['crime_type'].value_counts()

fig, ax = plt.subplots()
count.plot(kind='bar', ax=ax)
st.pyplot(fig)

# ---------------- PREDICTION ----------------
st.subheader("🧠 Prediction")

areas = sorted(data['location'].unique())
times = sorted(data['time'].unique())

a = st.selectbox("Area", areas, key="a1")
tp = st.selectbox("Time Pred", times, key="t2")

pred = data[(data['location'] == a) & (data['time'] == tp)]

score = len(pred)

if score >= 3:
    st.error("High Risk")
elif score == 2:
    st.warning("Medium Risk")
else:
    st.success("Low Risk")

# ---------------- WOMEN SAFETY ----------------
st.subheader("🚺 Women Safety")

wc = ["assault", "harassment", "robbery"]
wd = data[data['crime_type'].isin(wc)]

safe = wd.groupby('location').size().reset_index(name='count')
st.write(safe)

# ---------------- NIGHT ----------------
st.subheader("🌙 Night Safety")

nd = data[data['time'].str.lower() == "night"]
area_n = nd[nd['location'] == a]

if len(area_n) >= 3:
    st.error("Unsafe at night")
else:
    st.success("Safe at night")

# ---------------- DOWNLOAD FIXED ----------------
st.subheader("📥 Download Sorted Data")

sort_col = st.selectbox("Sort By", ["location", "crime_type", "time"], key="sort")

order = st.radio("Select Order", ["Ascending", "Descending"], key="order")

# FIXED LOGIC
ascending = (order == "Ascending")

sorted_df = filtered.sort_values(by=sort_col, ascending=ascending)

st.write("Preview:")
st.dataframe(sorted_df)

st.download_button(
    "Download CSV",
    sorted_df.to_csv(index=False),
    "sorted_data.csv"
)