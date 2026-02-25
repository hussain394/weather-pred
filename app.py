import streamlit as st
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor, GradientBoostingClassifier
from sklearn.metrics import r2_score, mean_squared_error, accuracy_score
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Patch for NumPy 2.0+
if not hasattr(np, "float_"):
    np.float_ = np.float64
if not hasattr(np, "int_"):
    np.int_=np.int64
if not hasattr(np, "bool_"):
    np.bool_ = np.bool_

from prophet import Prophet

from prophet import Prophet
import plotly.graph_objects as go

st.set_page_config(page_title="Weather Predictor Pro 🌦️", layout="wide")
st.title("🌤️ Weather Predictor App (Ultimate Version)")

# --- SESSION STATE ---
if "model" not in st.session_state: st.session_state.model = None
if "target_col" not in st.session_state: st.session_state.target_col = None
if "is_classification" not in st.session_state: st.session_state.is_classification = None
if "features" not in st.session_state: st.session_state.features = None
if "label_encoders" not in st.session_state: st.session_state.label_encoders = {}

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs(["Train Model", "Single Prediction", "Batch Prediction", "Time-Series Forecast"])

# --- TAB 1: TRAIN MODEL ---
with tab1:
    uploaded_file = st.file_uploader("📂 Upload Weather Dataset (CSV)", type=["csv"])
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.write("### Dataset Preview")
        st.dataframe(df.head())
        st.write("### 📈 Basic Statistics")
        st.write(df.describe(include="all"))

        target_col = st.selectbox("🎯 Select Target Column", df.columns)

        model_choice = st.selectbox("🛠️ Select Model", ["RandomForest", "GradientBoosting"])
        if st.button("🚀 Train Model"):
            X = df.drop(columns=[target_col])
            y = df[target_col]

            # Encode categorical features
            label_encoders = {}
            for col in X.columns:
                if X[col].dtype == "object":
                    le = LabelEncoder()
                    X[col] = le.fit_transform(X[col].astype(str))
                    label_encoders[col] = le

            is_classification = y.dtype == "object" or y.nunique() <= 10
            if is_classification:
                le_y = LabelEncoder()
                y = le_y.fit_transform(y.astype(str))
                label_encoders[target_col] = le_y

            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

            # Train model
            if model_choice == "RandomForest":
                model = RandomForestClassifier(random_state=42) if is_classification else RandomForestRegressor(random_state=42)
            else:
                model = GradientBoostingClassifier(random_state=42) if is_classification else GradientBoostingRegressor(random_state=42)

            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)

            # Evaluate
            if is_classification:
                acc = accuracy_score(y_test, y_pred)
                st.success(f"✅ Classification Accuracy: {acc:.3f}")
            else:
                r2 = r2_score(y_test, y_pred)
                rmse = np.sqrt(mean_squared_error(y_test, y_pred))
                st.success(f"✅ Regression R²: {r2:.3f}")
                st.info(f"RMSE: {rmse:.3f}")

            # Feature Importance
            st.subheader("🔍 Feature Importance")
            imp_df = pd.DataFrame({"Feature": X.columns, "Importance": model.feature_importances_}).sort_values("Importance", ascending=False)
            st.bar_chart(imp_df.set_index("Feature"))

            # Save to session
            st.session_state.model = model
            st.session_state.target_col = target_col
            st.session_state.is_classification = is_classification
            st.session_state.features = X.columns.tolist()
            st.session_state.label_encoders = label_encoders
            st.success("✅ Model trained and saved!")

# --- TAB 2: SINGLE PREDICTION ---
with tab2:
    if st.session_state.model is not None:
        st.subheader("🔮 Single Prediction")
        user_input = {}
        for col in st.session_state.features:
            user_input[col] = st.text_input(f"Enter value for {col}")
        if st.button("Predict Single"):
            input_df = pd.DataFrame([user_input])
            for col, le in st.session_state.label_encoders.items():
                if col in input_df.columns:
                    try:
                        input_df[col] = le.transform(input_df[col].astype(str))
                    except:
                        input_df[col] = 0
            input_df = input_df.apply(pd.to_numeric, errors="coerce").fillna(0)
            pred = st.session_state.model.predict(input_df)[0]
            if st.session_state.is_classification:
                le_y = st.session_state.label_encoders.get(st.session_state.target_col)
                pred = le_y.inverse_transform([int(pred)])[0]
            st.success(f"🌦️ Predicted {st.session_state.target_col}: {pred}")

# --- TAB 3: BATCH PREDICTION ---
with tab3:
    if st.session_state.model is not None:
        st.subheader("📁 Batch Prediction")
        pred_file = st.file_uploader("Upload CSV for Prediction", type=["csv"], key="batch_pred")
        if pred_file:
            new_df = pd.read_csv(pred_file)
            st.write("### Uploaded Data Preview")
            st.dataframe(new_df.head())
            for col, le in st.session_state.label_encoders.items():
                if col in new_df.columns:
                    try:
                        new_df[col] = le.transform(new_df[col].astype(str))
                    except:
                        new_df[col] = 0
            new_df = new_df.apply(pd.to_numeric, errors="coerce").fillna(0)
            preds = st.session_state.model.predict(new_df)
            if st.session_state.is_classification:
                le_y = st.session_state.label_encoders.get(st.session_state.target_col)
                preds = le_y.inverse_transform(preds.astype(int))
            new_df["Predicted_" + st.session_state.target_col] = preds
            st.dataframe(new_df.head())
            csv = new_df.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Download Predictions CSV", data=csv, file_name="predictions.csv", mime="text/csv")

# --- TAB 4: TIME-SERIES FORECAST ---
with tab4:
    st.subheader("📅 Time-Series Forecasting")

    ts_file = st.file_uploader(
        "Upload Time-Series CSV (columns: ds,date; y,value)",
        type=["csv"],
        key="ts_upload"
    )

    if ts_file:
        ts_df = pd.read_csv(ts_file)

        # Clean column names
        ts_df.columns = [c.strip() for c in ts_df.columns]

        # Ensure 'ds' and 'y' exist
        if 'ds' not in ts_df.columns or 'y' not in ts_df.columns:
            st.error("CSV must contain 'ds' (date) and 'y' (value) columns.")
        else:
            # Parse dates safely
            ts_df['ds'] = pd.to_datetime(ts_df['ds'], errors='coerce', infer_datetime_format=True)
            ts_df['y'] = pd.to_numeric(ts_df['y'], errors='coerce')

            # Drop invalid rows
            ts_df = ts_df.dropna(subset=['ds', 'y'])
            
            st.write("### Dataset Preview")
            st.dataframe(ts_df.head())

            periods = st.number_input("Predict Next N Days", min_value=1, max_value=365, value=7)

            if st.button("Forecast Time-Series"):
                try:
                    from prophet import Prophet  # make sure prophet is installed
                    import plotly.graph_objects as go

                    ts_model = Prophet(daily_seasonality=True)
                    ts_model.fit(ts_df)
                    future = ts_model.make_future_dataframe(periods=periods)
                    forecast = ts_model.predict(future)

                    # Plotly figure
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=forecast['ds'], y=forecast['yhat'], name="Predicted", line=dict(color='blue')
                    ))
                    fig.add_trace(go.Scatter(
                        x=forecast['ds'], y=forecast['yhat_upper'], name="Upper Bound", line=dict(color='red', dash='dot')
                    ))
                    fig.add_trace(go.Scatter(
                        x=forecast['ds'], y=forecast['yhat_lower'], name="Lower Bound", line=dict(color='green', dash='dot')
                    ))

                    st.plotly_chart(fig)
                except Exception as e:
                    st.error(f"Error during forecasting: {e}")
