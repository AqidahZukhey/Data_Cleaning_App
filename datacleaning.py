import streamlit as st
import pandas as pd

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Data Cleaning Tool",
    page_icon="🧹",
    layout="wide"
)

st.title("🧹 Data Cleaning Tool")
st.caption("Upload, inspect, clean, and download your dataset")

# -----------------------------
# Helper Functions
# -----------------------------
def load_data(uploaded_file):
    ext = uploaded_file.name.split(".")[-1].lower()
    if ext == "csv":
        df = pd.read_csv(uploaded_file)
    elif ext == "xlsx":
        df = pd.read_excel(uploaded_file)
    else:
        st.error("Unsupported file type")
        st.stop()

    bool_cols = df.select_dtypes(include="bool").columns
    df[bool_cols] = df[bool_cols].astype(str)

    return df


def missing_summary(df):
    return pd.DataFrame({
        "Column": df.columns,
        "Missing Count": df.isnull().sum(),
        "Missing %": (df.isnull().sum() / len(df) * 100).round(2)
    })


def duplicate_summary(df):
    return pd.DataFrame({
        "Column": df.columns,
        "Duplicate Count": [df[col].duplicated().sum() for col in df.columns]
    })


# -----------------------------
# File Upload
# -----------------------------
uploaded_file = st.file_uploader(
    "Upload CSV or Excel file",
    type=["csv", "xlsx"]
)

if uploaded_file:
    df = load_data(uploaded_file)

    if "clean_df" not in st.session_state:
        st.session_state.clean_df = df.copy()

    clean_df = st.session_state.clean_df

    # -----------------------------
    # Tabs Layout (Different UI)
    # -----------------------------
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📄 Preview", "📊 Overview", "🧹 Cleaning", "⬇️ Download"]
    )

    # =============================
    # Preview
    # =============================
    with tab1:
        st.subheader("Dataset Preview")
        st.dataframe(clean_df.head())

    # =============================
    # Overview
    # =============================
    with tab2:
        st.subheader("Dataset Overview")

        c1, c2, c3 = st.columns(3)
        c1.metric("Rows", clean_df.shape[0])
        c2.metric("Columns", clean_df.shape[1])
        c3.metric("Total Missing", clean_df.isnull().sum().sum())

        st.write("### Missing Values Summary")
        miss_df = missing_summary(clean_df)
        st.dataframe(miss_df[miss_df["Missing Count"] > 0])

        st.write("### Duplicate Values Summary")
        dup_df = duplicate_summary(clean_df)
        st.dataframe(dup_df[dup_df["Duplicate Count"] > 0])

    # =============================
    # Cleaning
    # =============================
    with tab3:
        st.subheader("Data Cleaning Actions")

        col = st.selectbox("Select Column", clean_df.columns)

        action = st.radio(
            "Select Action",
            ["Fill Missing Values", "Drop Column", "Remove Duplicate Rows"]
        )

        if action == "Fill Missing Values":
            if pd.api.types.is_numeric_dtype(clean_df[col]):
                method = st.selectbox("Fill Method", ["Mean", "Median"])
            else:
                method = st.selectbox("Fill Method", ["Mode", "Constant"])

            const_value = None
            if method == "Constant":
                const_value = st.text_input("Enter constant value")

            if st.button("Apply Fill"):
                if method == "Mean":
                    clean_df[col].fillna(clean_df[col].mean(), inplace=True)
                elif method == "Median":
                    clean_df[col].fillna(clean_df[col].median(), inplace=True)
                elif method == "Mode":
                    clean_df[col].fillna(clean_df[col].mode()[0], inplace=True)
                elif method == "Constant":
                    clean_df[col].fillna(const_value, inplace=True)

                st.success("Missing values filled successfully")

        elif action == "Drop Column":
            if st.button("Drop Selected Column"):
                clean_df.drop(columns=[col], inplace=True)
                st.success("Column dropped")

        elif action == "Remove Duplicate Rows":
            if st.button("Remove Duplicates"):
                before = len(clean_df)
                clean_df.drop_duplicates(inplace=True)
                after = len(clean_df)
                st.success(f"Removed {before - after} duplicate rows")

        st.session_state.clean_df = clean_df
        st.write("### Updated Preview")
        st.dataframe(clean_df.head())

    # =============================
    # Download
    # =============================
    with tab4:
        st.subheader("Download Cleaned Dataset")

        csv = clean_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="cleaned_data.csv",
            mime="text/csv"
        )

else:
    st.info("Upload a .CSV or .XLSX file to begin cleaning. XLS file is not supported")
