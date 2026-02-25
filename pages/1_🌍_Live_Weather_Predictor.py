import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import pydeck as pdk
from datetime import datetime, timedelta
from prophet import Prophet
from prophet.plot import plot_plotly
import requests


# ---------------- CUSTOM PAGE STYLE ----------------
page_bg = """
<style>
/* Global background gradient */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(to bottom right, #e0f7fa, #fce4ec);
    color: #333333;
    font-family: 'Poppins', sans-serif;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: rgba(255, 255, 255, 0.9);
    border-right: 2px solid #ddd;
}

/* Headers */
h1, h2, h3 {
    color: #0077b6 !important;
    font-weight: 700;
}

/* Metric boxes */
div[data-testid="stMetricValue"] {
    color: #0288d1 !important;
    font-weight: bold;
}

/* Buttons */
div.stButton > button {
    background-color: #0077b6;
    color: white;
    border-radius: 8px;
    padding: 0.5em 1.2em;
    font-weight: 600;
    border: none;
    transition: all 0.3s ease-in-out;
}
div.stButton > button:hover {
    background-color: #023e8a;
    transform: scale(1.05);
}

/* Info and success boxes */
.stAlert {
    border-radius: 10px !important;
    padding: 15px;
}

/* Tables */
.css-1v3fvcr, .stDataFrame {
    background-color: rgba(255,255,255,0.8) !important;
    border-radius: 10px;
    padding: 10px;
}

/* Chart background transparency */
.js-plotly-plot {
    background-color: rgba(255, 255, 255, 0.85);
    border-radius: 10px;
    padding: 10px;
}
</style>
"""
st.markdown(page_bg, unsafe_allow_html=True)


# ---------------- PAGE SETUP ----------------
st.set_page_config(page_title="🌍 Weather Intelligence Dashboard", layout="wide")
st.title("🌤️ Live Weather Intelligence Dashboard")
st.markdown("""
<div style="
    background: linear-gradient(90deg, #0077b6, #00b4d8, #90e0ef);
    padding: 1rem;
    border-radius: 12px;
    text-align: center;
    color: white;
    font-size: 20px;
    font-weight: 600;">
    🌤️ Explore live weather, forecasts, AI trends, and global climate insights!
</div>
""", unsafe_allow_html=True)

st.caption("Powered by WeatherAPI — Forecast, Compare, and Analyze Weather Patterns Globally")

# ---------------- SETTINGS ----------------
API_KEY = "19af8d1633f94b8191564820252210"
BASE_URL = "http://api.weatherapi.com/v1"
# 🌈 --- Dynamic Background Based on Weather Condition ---
def apply_dynamic_bg(condition: str):
    """Set background color theme dynamically based on current weather condition."""
    condition = condition.lower()
    if "sun" in condition:
        gradient = "linear-gradient(to bottom right, #ffe259, #ffa751)"  # Sunny
    elif "rain" in condition or "shower" in condition:
        gradient = "linear-gradient(to bottom right, #74ebd5, #ACB6E5)"  # Rainy
    elif "cloud" in condition or "overcast" in condition:
        gradient = "linear-gradient(to bottom right, #bdc3c7, #2c3e50)"  # Cloudy
    elif "snow" in condition:
        gradient = "linear-gradient(to bottom right, #e0eafc, #cfdef3)"  # Snowy
    elif "storm" in condition or "thunder" in condition:
        gradient = "linear-gradient(to bottom right, #232526, #414345)"  # Stormy
    else:
        gradient = "linear-gradient(to bottom right, #89f7fe, #66a6ff)"  # Default clear sky

    st.markdown(f"""
    <style>
    [data-testid="stAppViewContainer"] {{
        background: {gradient};
        color: #222;
        font-family: 'Poppins', sans-serif;
    }}
    [data-testid="stSidebar"] {{
        background: rgba(255, 255, 255, 0.9);
        border-right: 2px solid #ddd;
    }}
    h1, h2, h3 {{
        color: #0a2472 !important;
        font-weight: 700;
    }}
    div.stButton > button {{
        background-color: #0077b6;
        color: white;
        border-radius: 8px;
        padding: 0.5em 1.2em;
        font-weight: 600;
        border: none;
        transition: all 0.3s ease-in-out;
    }}
    div.stButton > button:hover {{
        background-color: #023e8a;
        transform: scale(1.05);
    }}
    .stAlert {{
        border-radius: 10px !important;
        padding: 15px;
    }}
    .js-plotly-plot {{
        background-color: rgba(255,255,255,0.85);
        border-radius: 10px;
        padding: 10px;
    }}
    </style>
    """, unsafe_allow_html=True)


# ---------------- SIDEBAR NAVIGATION ----------------
st.sidebar.title("🌐 Navigation")
page = st.sidebar.radio("Go to", [
    "📊 Live Forecast",
    "🌡️ Compare Cities",
    "📈 Historical + Predictive Trends",
    "🗺️ Global Weather Map",
    "⚠️ Weather News & Alerts" ,
    "🌦️ Smart Forecasting & AI Predictions"
    "🛰️ Global & Interactive Maps",
    "🌤️ Air Quality & Pollution Index",
    "☁️ Cloud & Rain Radar Animation",
    "🤖 AI Weather Assistant"
])

# ---------------- FUNCTION: FETCH WEATHER ----------------
def fetch_weather(city, days=5):
    url = f"{BASE_URL}/forecast.json?key={API_KEY}&q={city}&days={days}&aqi=no&alerts=no"
    r = requests.get(url)
    data = r.json()
    if "error" in data:
        st.error(data["error"]["message"])
        return None
    return data


# ---------------- PAGE 1: LIVE FORECAST ----------------
if page == "📊 Live Forecast":
    location = st.text_input("🏙️ Enter City or Country", "London")

    if st.button("Get Forecast"):
        data = fetch_weather(location)
        if data:
            loc = data["location"]
            current = data["current"]
            forecast = data["forecast"]["forecastday"]

            st.success(f"✅ Forecast for {loc['name']}, {loc['country']}")

            # --- CURRENT WEATHER ---
            col1, col2, col3 = st.columns(3)
            col1.metric("🌡️ Temperature (°C)", f"{current['temp_c']}°C")
            col2.metric("💨 Wind (kph)", current['wind_kph'])
            col3.metric("☁️ Condition", current['condition']['text'])

            # --- SMART INSIGHT ---
            avg_temp = sum([d["day"]["avgtemp_c"] for d in forecast]) / len(forecast)
            rainy_days = sum(["rain" in d["day"]["condition"]["text"].lower() for d in forecast])
            st.info(f"📈 This week in **{loc['name']}** will average around **{avg_temp:.1f}°C** "
                    f"with **{rainy_days} rainy day(s)** expected. Great time to plan accordingly! ☔")

            # --- 5-DAY FORECAST TABLE ---
            forecast_data = [{
                "Date": d["date"],
                "Condition": d["day"]["condition"]["text"],
                "AvgTemp (°C)": d["day"]["avgtemp_c"],
                "MaxTemp (°C)": d["day"]["maxtemp_c"],
                "MinTemp (°C)": d["day"]["mintemp_c"],
                "Humidity (%)": d["day"]["avghumidity"]
            } for d in forecast]

            df_forecast = pd.DataFrame(forecast_data)
            st.dataframe(df_forecast, use_container_width=True)

            # --- PLOT TEMPERATURE TREND ---
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df_forecast["Date"], y=df_forecast["MaxTemp (°C)"], name="Max Temp", line=dict(color="red")))
            fig.add_trace(go.Scatter(x=df_forecast["Date"], y=df_forecast["MinTemp (°C)"], name="Min Temp", line=dict(color="blue")))
            fig.add_trace(go.Scatter(x=df_forecast["Date"], y=df_forecast["AvgTemp (°C)"], name="Avg Temp", line=dict(color="green", dash="dot")))
            fig.update_layout(title=f"🌦️ 5-Day Temperature Trend for {loc['name']}", xaxis_title="Date", yaxis_title="Temperature (°C)")
            st.plotly_chart(fig, use_container_width=True)


# ---------------- PAGE 2: COMPARE CITIES ----------------
elif page == "🌡️ Compare Cities":
    st.subheader("Compare Weather Between Cities 🌍")

    cities = st.text_input("Enter cities (comma-separated)", "London, Paris, New York").split(",")
    days = st.slider("Days to Forecast", 1, 5, 3)
    city_data = []

    for city in cities:
        city = city.strip()
        data = fetch_weather(city, days)
        if data:
            forecast = data["forecast"]["forecastday"]
            for d in forecast:
                city_data.append({
                    "City": data["location"]["name"],
                    "Date": d["date"],
                    "AvgTemp (°C)": d["day"]["avgtemp_c"]
                })

    if city_data:
        df = pd.DataFrame(city_data)
        fig = go.Figure()
        for city in df["City"].unique():
            sub = df[df["City"] == city]
            fig.add_trace(go.Scatter(x=sub["Date"], y=sub["AvgTemp (°C)"], mode="lines+markers", name=city))
        fig.update_layout(title="🌡️ Temperature Comparison", xaxis_title="Date", yaxis_title="Avg Temp (°C)")
        st.plotly_chart(fig, use_container_width=True)


# ---------------- PAGE 3: HISTORICAL + PREDICTIVE ----------------
elif page == "📈 Historical + Predictive Trends":
    st.subheader("📅 Historical + AI-Powered Prediction")
    city = st.text_input("Enter City", "London")
    days_back = st.slider("Past days for history", 7, 30, 14)

    if st.button("Fetch History + Predict"):
        try:
            dates = [(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(days_back, 0, -1)]
            records = []
            for d in dates:
                url = f"{BASE_URL}/history.json?key={API_KEY}&q={city}&dt={d}"
                res = requests.get(url).json()
                if "error" not in res:
                    records.append({
                        "ds": d,
                        "y": res["forecast"]["forecastday"][0]["day"]["avgtemp_c"]
                    })

            df = pd.DataFrame(records)
            st.write("### Past Temperature Data", df.tail())

            # Prophet prediction
            model = Prophet(daily_seasonality=True)
            model.fit(df)
            future = model.make_future_dataframe(periods=7)
            forecast = model.predict(future)

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df["ds"], y=df["y"], name="Historical", line=dict(color="blue")))
            fig.add_trace(go.Scatter(x=forecast["ds"], y=forecast["yhat"], name="Predicted", line=dict(color="green", dash="dot")))
            fig.update_layout(title=f"📈 Historical & 7-Day Predicted Temperature for {city}", xaxis_title="Date", yaxis_title="Temp (°C)")
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error fetching or forecasting: {e}")


# ---------------- PAGE 4: GLOBAL MAP ----------------
elif page == "🗺️ Global Weather Map":
    st.subheader("🗺️ Global Weather Visualization")

    cities = ["London", "Tokyo", "New York", "Mumbai", "Paris", "Sydney", "Cairo", "Moscow"]
    data_list = []
    for city in cities:
        d = fetch_weather(city)
        if d:
            data_list.append({
                "City": city,
                "lat": d["location"]["lat"],
                "lon": d["location"]["lon"],
                "temp": d["current"]["temp_c"]
            })

    df = pd.DataFrame(data_list)
    st.dataframe(df)

    st.pydeck_chart(pdk.Deck(
        map_style="mapbox://styles/mapbox/light-v9",
        initial_view_state=pdk.ViewState(latitude=20, longitude=0, zoom=1.2),
        layers=[
            pdk.Layer(
                "ScatterplotLayer",
                data=df,
                get_position=["lon", "lat"],
                get_radius=500000,
                get_color="[200, 30, 0, 160]",
                pickable=True
            ),
            pdk.Layer(
                "TextLayer",
                data=df,
                get_position=["lon", "lat"],
                get_text="City",
                get_color="[0, 0, 0, 255]",
                get_size=16
            )
        ]
    ))
# ---------------- PAGE 5: WEATHER NEWS & ALERTS ----------------
elif page == "⚠️ Weather News & Alerts":
    st.subheader("📰 Weather News & Alerts")

    # Step 1: Fetch all countries + cities
    countries_url = "https://countriesnow.space/api/v0.1/countries"
    try:
        countries_resp = requests.get(countries_url).json()
        countries_list = [c["country"] for c in countries_resp["data"]]
    except Exception as e:
        st.error(f"Error fetching countries: {e}")
        countries_list = []

    country = st.selectbox("Select Country", countries_list)

    # Step 2: Fetch cities for selected country
    cities_list = []
    try:
        if country:
            for c in countries_resp["data"]:
                if c["country"] == country:
                    cities_list = c.get("cities", [])
                    break
    except:
        cities_list = []

    # Allow manual entry if cities list is empty
    if not cities_list:
        city = st.text_input("Enter City Name", "")
    else:
        city = st.selectbox("Select City", cities_list)

    if st.button("Get Weather Alerts") and city:
        try:
            url = f"{BASE_URL}/forecast.json?key={API_KEY}&q={city}&days=5&aqi=no&alerts=yes"
            response = requests.get(url)
            data = response.json()

            if "error" in data:
                st.error(f"⚠️ {data['error']['message']}")
            else:
                alerts = data.get("alerts", {}).get("alert", [])

                if not alerts:
                    st.success(f"No active weather alerts for {city}, {country}.")
                else:
                    st.warning(f"{len(alerts)} Active Alerts for {city}, {country}:")
                    alert_data = []
                    for alert in alerts:
                        alert_data.append({
                            "Headline": alert.get("headline", ""),
                            "Severity": alert.get("severity", ""),
                            "Areas": alert.get("areas", ""),
                            "Category": alert.get("category", ""),
                            "Date": alert.get("date", ""),
                            "Expires": alert.get("expires", "")
                        })

                    df_alerts = pd.DataFrame(alert_data)
                    st.dataframe(df_alerts, use_container_width=True)

                    # Plot alerts by severity
                    if not df_alerts.empty:
                        severity_counts = df_alerts["Severity"].value_counts()
                        fig_alert = go.Figure(go.Bar(
                            x=severity_counts.index,
                            y=severity_counts.values,
                            marker_color="orange"
                        ))
                        fig_alert.update_layout(
                            title=f"Weather Alerts by Severity for {city}, {country}",
                            xaxis_title="Severity",
                            yaxis_title="Number of Alerts"
                        )
                        st.plotly_chart(fig_alert, use_container_width=True)

        except Exception as e:
            st.error(f"❌ Error fetching alerts: {e}")
# ---------------- PAGE 6: SMART FORECASTING ----------------
elif page == "🌦️ Smart Forecasting & AI Predictions":
    st.subheader("🤖 Smart Forecasting & AI Predictions")
    st.markdown("""
    Advanced analytics powered by **Prophet** and **machine learning** models.  
    Get extended forecasts, seasonal trends, and AI-based predictions for any city. 🔍
    """)

    location_smart = st.text_input("Enter City or Country", "London")

    if st.button("Run Smart Forecast"):
        try:
            # Fetch historical + forecast data from your API
            url = f"{BASE_URL}/forecast.json?key={API_KEY}&q={location_smart}&days=10&aqi=no&alerts=no"
            response = requests.get(url)
            data = response.json()

            if "error" in data:
                st.error(f"⚠️ {data['error']['message']}")
            else:
                # Prepare data for Prophet
                forecast_days = data["forecast"]["forecastday"]
                df = pd.DataFrame({
                    "ds": [d["date"] for d in forecast_days],
                    "y": [d["day"]["avgtemp_c"] for d in forecast_days]
                })

                st.success(f"✅ Data loaded for {location_smart}")

                # Fit Prophet Model
                with st.spinner("Training AI prediction model..."):
                    model = Prophet(daily_seasonality=True)
                    model.fit(df)
                    future = model.make_future_dataframe(periods=14)
                    forecast = model.predict(future)

                # Plot Prophet Forecast
                st.subheader("📉 Extended Temperature Forecast (AI-Generated)")
                fig_forecast = plot_plotly(model, forecast)
                st.plotly_chart(fig_forecast, use_container_width=True)

                # Seasonal Insights
                st.subheader("📊 Seasonal Insights")
                avg_temp = df["y"].mean()
                last_week = df["y"].iloc[-7:].mean()
                diff = round(last_week - avg_temp, 2)

                if diff > 0:
                    st.info(f"🌡️ This week is {diff}°C warmer than usual.")
                else:
                    st.info(f"❄️ This week is {abs(diff)}°C cooler than usual.")

                # Trend Analysis
                trend_fig = go.Figure()
                trend_fig.add_trace(go.Scatter(
                    x=forecast["ds"], y=forecast["yhat"],
                    mode='lines', name="Predicted Temperature", line=dict(color="orange")
                ))
                trend_fig.update_layout(
                    title=f"📈 Temperature Trend Analysis for {location_smart}",
                    xaxis_title="Date",
                    yaxis_title="Temperature (°C)"
                )
                st.plotly_chart(trend_fig, use_container_width=True)

                # Summary Stats
                st.subheader("📘 Summary Stats")
                st.write(f"**Average Temperature:** {avg_temp:.2f} °C")
                st.write(f"**Predicted Next Week Avg:** {forecast['yhat'].iloc[-7:].mean():.2f} °C")

        except Exception as e:
            st.error(f"❌ Error fetching or predicting: {e}")
            
elif page == "🛰️ Global & Interactive Maps":
    st.subheader("🛰️ Global & Interactive Weather Visualization")
    st.markdown("""
        Use the map below to explore **live global weather data**, including:
        - 🌡️ Temperature heat intensity  
        - 💧 Humidity distribution  
        - ⚠️ Active weather alerts
    """)

    cities = [
        "London", "New York", "Paris", "Tokyo", "Mumbai",
        "Sydney", "Cairo", "Moscow", "Rio de Janeiro", "Cape Town"
    ]
    data_list = []

    # --- FETCH GLOBAL WEATHER DATA ---
    for city in cities:
        try:
            data = fetch_weather(city)
            if data:
                data_list.append({
                    "City": data["location"]["name"],
                    "Country": data["location"]["country"],
                    "lat": data["location"]["lat"],
                    "lon": data["location"]["lon"],
                    "temp": data["current"]["temp_c"],
                    "humidity": data["current"]["humidity"],
                    "condition": data["current"]["condition"]["text"]
                })
            else:
                st.warning(f"⚠️ No data for {city}")
        except Exception as e:
            st.warning(f"⚠️ Failed to fetch {city}: {e}")

    df_map = pd.DataFrame(data_list)

    if df_map.empty:
        st.error(
            "❌ Could not load any global weather data.\n"
            "Check your API key, internet connection, or API limits."
        )
    else:
        st.dataframe(df_map, use_container_width=True)

        # --- TEMPERATURE HEATMAP (Plotly, no Mapbox token required) ---
        st.subheader("🌡️ Global Temperature Heatmap")
        fig_temp = go.Figure(go.Densitymapbox(
            lat=df_map["lat"],
            lon=df_map["lon"],
            z=df_map["temp"],
            radius=40,
            colorscale="Jet",
            showscale=True,
            colorbar_title="Temp °C"
        ))
        fig_temp.update_layout(
            mapbox=dict(style="open-street-map", center={"lat": 20, "lon": 0}, zoom=1),
            margin={"r": 0, "t": 50, "l": 0, "b": 0},
            title="🌡️ Global Temperature Heatmap"
        )
        st.plotly_chart(fig_temp, use_container_width=True)

        # --- HUMIDITY MAP (PyDeck) ---
        st.subheader("💧 Global Humidity Distribution (3D View)")
        st.pydeck_chart(pdk.Deck(
            map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
            initial_view_state=pdk.ViewState(latitude=20, longitude=0, zoom=1.3),
            layers=[
                pdk.Layer(
                    "ColumnLayer",
                    data=df_map,
                    get_position=["lon", "lat"],
                    get_elevation="humidity * 500",
                    elevation_scale=2,
                    radius=80000,
                    get_fill_color="[humidity*2,120,180,200]",
                    pickable=True
                ),
                pdk.Layer(
                    "TextLayer",
                    data=df_map,
                    get_position=["lon", "lat"],
                    get_text="City",
                    get_size=14,
                    get_color="[0,0,0]"
                )
            ],
            tooltip={"text": "{City}\nTemp: {temp}°C\nHumidity: {humidity}%\nCondition: {condition}"}
        ))

        # --- WEATHER ALERTS ---
        st.subheader("⚠️ Global Weather Alerts Overview")
        active_alerts = []
        for city in cities:
            try:
                data = fetch_weather(city, days=1)
                alerts = data.get("alerts", {}).get("alert", [])
                for alert in alerts:
                    active_alerts.append({
                        "City": city,
                        "Headline": alert.get("headline", ""),
                        "Severity": alert.get("severity", ""),
                        "Lat": data["location"]["lat"],
                        "Lon": data["location"]["lon"]
                    })
            except:
                continue

        if active_alerts:
            df_alerts = pd.DataFrame(active_alerts)
            st.warning(f"{len(df_alerts)} Active Alerts Worldwide 🌩️")
            fig_alerts = go.Figure(go.Scattermapbox(
                lat=df_alerts["Lat"],
                lon=df_alerts["Lon"],
                mode="markers+text",
                text=df_alerts["City"],
                marker=dict(size=12, color="red", opacity=0.8)
            ))
            fig_alerts.update_layout(
                mapbox=dict(style="open-street-map", center={"lat": 20, "lon": 0}, zoom=1),
                margin={"r":0,"t":50,"l":0,"b":0},
                title="⚠️ Global Active Weather Alerts"
            )
            st.plotly_chart(fig_alerts, use_container_width=True)
        else:
            st.success("✅ No major weather alerts detected globally.")
            
elif page == "🌤️ Air Quality & Pollution Index":
    st.subheader("🌤️ Air Quality & Pollution Index")
    st.markdown("""
    Get real-time **Air Quality Data** for any major city worldwide 🌍  
    Includes:  
    - 🟢 AQI (Air Quality Index)  
    - 🌫️ PM2.5, PM10  
    - 🧪 CO, NO₂, O₃, SO₂  
    """)

    # --- City Input ---
    city = st.text_input("🏙️ Enter City Name", "Mumbai")

    if st.button("🔍 Fetch Air Quality Data"):
        try:
            # Fetch AQI data
            url = f"{BASE_URL}/current.json?key={API_KEY}&q={city}&aqi=yes"
            response = requests.get(url)
            data = response.json()

            if "error" in data:
                st.error(f"❌ {data['error']['message']}")
            else:
                location = data["location"]["name"]
                country = data["location"]["country"]
                aqi_data = data["current"]["air_quality"]

                # --- Display Raw AQI Numbers ---
                st.write(f"### 🌍 Location: {location}, {country}")

                # Extract key metrics
                aqi_values = {
                    "PM2.5": aqi_data.get("pm2_5", 0),
                    "PM10": aqi_data.get("pm10", 0),
                    "CO": aqi_data.get("co", 0),
                    "NO₂": aqi_data.get("no2", 0),
                    "O₃": aqi_data.get("o3", 0),
                    "SO₂": aqi_data.get("so2", 0)
                }

                df_aqi = pd.DataFrame(aqi_values.items(), columns=["Pollutant", "Concentration (µg/m³)"])

                # --- Compute Overall AQI (simplified logic) ---
                avg_aqi = sum(aqi_values.values()) / len(aqi_values)

                def get_aqi_color(value):
                    if value <= 50:
                        return "🟢 Good"
                    elif value <= 100:
                        return "🟡 Moderate"
                    elif value <= 150:
                        return "🟠 Unhealthy for Sensitive Groups"
                    elif value <= 200:
                        return "🔴 Unhealthy"
                    elif value <= 300:
                        return "🟣 Very Unhealthy"
                    else:
                        return "⚫ Hazardous"

                aqi_status = get_aqi_color(avg_aqi)

                st.metric(label="🌡️ Overall Air Quality Index (AQI)", value=f"{avg_aqi:.1f}", delta=aqi_status)

                # --- Plot AQI Bar Chart ---
                fig = go.Figure(go.Bar(
                    x=df_aqi["Pollutant"],
                    y=df_aqi["Concentration (µg/m³)"],
                    marker_color=[
                        "green" if v <= 50 else
                        "yellow" if v <= 100 else
                        "orange" if v <= 150 else
                        "red" if v <= 200 else
                        "purple" if v <= 300 else "black"
                        for v in df_aqi["Concentration (µg/m³)"]
                    ]
                ))
                fig.update_layout(
                    title=f"💨 Air Pollution Breakdown for {location}",
                    xaxis_title="Pollutant",
                    yaxis_title="Concentration (µg/m³)",
                    template="plotly_white",
                )
                st.plotly_chart(fig, use_container_width=True)

                # --- Health Recommendation ---
                st.markdown("### 🧭 Health Recommendation:")
                if avg_aqi <= 50:
                    st.success("✅ Air quality is good. Enjoy outdoor activities!")
                elif avg_aqi <= 100:
                    st.info("🙂 Air quality is acceptable, but sensitive people should limit prolonged outdoor exertion.")
                elif avg_aqi <= 150:
                    st.warning("⚠️ Unhealthy for sensitive groups — reduce outdoor activity.")
                elif avg_aqi <= 200:
                    st.error("🚫 Air quality is poor. Avoid outdoor activities.")
                else:
                    st.error("☠️ Hazardous air quality. Stay indoors and wear a mask.")

        except Exception as e:
            st.error(f"❌ Error fetching air quality data: {e}")
elif page == "☁️ Cloud & Rain Radar Animation":
    st.subheader("☁️ Cloud & Rain Radar Animation")
    st.markdown("""
    Visualize **live rainfall and cloud coverage** changing over time 🌧️  
    - 🕒 Shows hourly data for the **past 12 hours**  
    - 🌀 Animates cloud/rain intensity on a world map  
    - 🧭 Data updates automatically from your weather API  
    """)

    # --- Select City ---
    city = st.text_input("🏙️ Enter City Name", "London")

    if st.button("🎬 Generate Radar Animation"):
        try:
            # Fetch forecast data (past hours)
            url = f"{BASE_URL}/forecast.json?key={API_KEY}&q={city}&days=1&aqi=no&alerts=no"
            res = requests.get(url).json()

            if "error" in res:
                st.error(f"❌ {res['error']['message']}")
            else:
                location = res["location"]["name"]
                country = res["location"]["country"]
                lat = res["location"]["lat"]
                lon = res["location"]["lon"]

                # Collect last 12 hours of data
                hours_data = res["forecast"]["forecastday"][0]["hour"]
                df = pd.DataFrame([{
                    "time": h["time"],
                    "rain": h["precip_mm"],
                    "cloud": h["cloud"],
                    "temp": h["temp_c"]
                } for h in hours_data[-12:]])

                # --- Normalize values for color intensity ---
                df["rain_norm"] = df["rain"] / (df["rain"].max() + 0.1)
                df["cloud_norm"] = df["cloud"] / 100

                st.write(f"### 📍 Location: {location}, {country}")
                st.dataframe(df[["time", "rain", "cloud", "temp"]])

                # --- Animated Radar Map (Plotly) ---
                frames = []
                for i, row in df.iterrows():
                    frame = go.Frame(
                        data=[
                            go.Scattergeo(
                                lon=[lon],
                                lat=[lat],
                                mode="markers",
                                marker=dict(
                                    size=40 + row["cloud_norm"] * 60,
                                    color=f"rgba(0, 0, 255, {0.3 + row['rain_norm'] * 0.7})",
                                    line=dict(width=1, color="blue")
                                ),
                                name=row["time"]
                            )
                        ],
                        name=row["time"]
                    )
                    frames.append(frame)

                fig = go.Figure(
                    data=[
                        go.Scattergeo(
                            lon=[lon],
                            lat=[lat],
                            mode="markers",
                            marker=dict(size=30, color="rgba(0,0,255,0.5)")
                        )
                    ],
                    layout=go.Layout(
                        title=f"☁️ Rainfall & Cloud Animation — {location}, {country}",
                        geo=dict(
                            scope="world",
                            projection_type="natural earth",
                            showland=True,
                            landcolor="rgb(217, 217, 217)",
                            showcountries=True,
                            center={"lat": lat, "lon": lon},
                            lataxis_range=[lat - 20, lat + 20],
                            lonaxis_range=[lon - 20, lon + 20],
                        ),
                        updatemenus=[{
                            "type": "buttons",
                            "showactive": False,
                            "buttons": [
                                {"label": "▶️ Play", "method": "animate", "args": [None, {"frame": {"duration": 700, "redraw": True}, "fromcurrent": True}]},
                                {"label": "⏸ Pause", "method": "animate", "args": [[None], {"frame": {"duration": 0}, "mode": "immediate"}]}
                            ]
                        }]
                    ),
                    frames=frames
                )

                st.plotly_chart(fig, use_container_width=True)

                # --- Summary Stats ---
                st.markdown("### 🌧️ Rainfall Summary (Last 12 hrs)")
                st.line_chart(df.set_index("time")[["rain", "cloud"]])

        except Exception as e:
            st.error(f"❌ Error generating radar animation: {e}")

elif page == "☁️ Cloud & Rain Radar Animation":
    st.subheader("☁️ Cloud & Rain Radar Animation")
    st.markdown("""
    Visualize **live rainfall and cloud coverage** changing over time 🌧️  
    - 🕒 Shows hourly data for the **past 12 hours**  
    - 🌀 Animates cloud/rain intensity on a world map  
    - 🧭 Data updates automatically from your weather API  
    """)

    # --- Select City ---
    city = st.text_input("🏙️ Enter City Name", "London")

    if st.button("🎬 Generate Radar Animation"):
        try:
            # Fetch forecast data (past hours)
            url = f"{BASE_URL}/forecast.json?key={API_KEY}&q={city}&days=1&aqi=no&alerts=no"
            res = requests.get(url).json()

            if "error" in res:
                st.error(f"❌ {res['error']['message']}")
            else:
                location = res["location"]["name"]
                country = res["location"]["country"]
                lat = res["location"]["lat"]
                lon = res["location"]["lon"]

                # Collect last 12 hours of data
                hours_data = res["forecast"]["forecastday"][0]["hour"]
                df = pd.DataFrame([{
                    "time": h["time"],
                    "rain": h["precip_mm"],
                    "cloud": h["cloud"],
                    "temp": h["temp_c"]
                } for h in hours_data[-12:]])

                # --- Normalize values for color intensity ---
                df["rain_norm"] = df["rain"] / (df["rain"].max() + 0.1)
                df["cloud_norm"] = df["cloud"] / 100

                st.write(f"### 📍 Location: {location}, {country}")
                st.dataframe(df[["time", "rain", "cloud", "temp"]])

                # --- Animated Radar Map (Plotly) ---
                frames = []
                for i, row in df.iterrows():
                    frame = go.Frame(
                        data=[
                            go.Scattergeo(
                                lon=[lon],
                                lat=[lat],
                                mode="markers",
                                marker=dict(
                                    size=40 + row["cloud_norm"] * 60,
                                    color=f"rgba(0, 0, 255, {0.3 + row['rain_norm'] * 0.7})",
                                    line=dict(width=1, color="blue")
                                ),
                                name=row["time"]
                            )
                        ],
                        name=row["time"]
                    )
                    frames.append(frame)

                fig = go.Figure(
                    data=[go.Scattergeo(lon=[lon], lat=[lat], mode="markers")],
                    frames=frames
                )
                st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"❌ Error generating radar animation: {e}")
            
elif page == "🤖 AI Weather Assistant":
    st.subheader("🤖 AI Weather Assistant")
    st.markdown("""
    Ask any weather-related question and get **AI-powered answers** 🌤️  
    Examples:
    - “Will it rain tomorrow in Paris?”  
    - “What’s the UV index today in Mumbai?”  
    """)

    user_question = st.text_input("💬 Ask your weather question:", "")

    if st.button("Ask AI") and user_question.strip():
        try:
            import requests
            import google.generativeai as genai

            # --- Fetch city from question (basic parsing) ---
            import re
            city_match = re.findall(r"in (\w+)", user_question)
            city = city_match[0] if city_match else "London"

            # --- Fetch weather data from WeatherAPI ---
            url = f"{BASE_URL}/forecast.json?key={API_KEY}&q={city}&days=2"
            weather_data = requests.get(url).json()

            if "error" in weather_data:
                st.error(f"❌ {weather_data['error']['message']}")
            else:
                today = weather_data["forecast"]["forecastday"][0]["day"]
                tomorrow = weather_data["forecast"]["forecastday"][1]["day"]

                context = f"""
                Weather data for {city}:
                Today - Temp: {today['avgtemp_c']}°C, Condition: {today['condition']['text']}, UV Index: {today['uv']}
                Tomorrow - Temp: {tomorrow['avgtemp_c']}°C, Condition: {tomorrow['condition']['text']}, UV Index: {tomorrow['uv']}
                """

                # --- Configure Google Gemini API ---
                genai.configure(api_key="AIzaSyA5zqQxnNr5J0DNP1tGspOqAjxiYzHMB9c")

                prompt = f"""
                Using the following weather data, answer the user's question concisely and friendly.
                {context}
                Question: {user_question}
                """

                response = genai.generate_text(model="models/text-bison-001", prompt=prompt)
                st.markdown(f"### 📝 AI Answer:\n{response.text}")

        except Exception as e:
            st.error(f"❌ Error fetching AI response: {e}")
