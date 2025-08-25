# streamlit_app.py
import streamlit as st
import pandas as pd
import requests
import io

st.set_page_config(page_title="Data Processor", layout="centered")

st.title("📊 Data Processor Interface")
st.write("Upload a CSV or JSON file, fetch one from a URL, or paste raw text.")

# Tabs for input modes
tab1, tab2, tab3 = st.tabs(["📁 Upload File", "🌐 Fetch from URL", "📝 Manual Text Entry"])

# 📁 Upload File Tab
with tab1:
    uploaded_file = st.file_uploader("Choose a CSV or JSON file", type=["csv", "json"])
    if uploaded_file:
        df = None
        try:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith(".json"):
                df = pd.read_json(uploaded_file)
            else:
                st.warning("Unsupported file format. Use CSV or JSON.")
        except Exception as e:
            st.error(f"Failed to read file: {e}")

        if df is not None:
            st.subheader("📄 Data Preview")
            st.dataframe(df)
            st.write(f"✅ Columns: {list(df.columns)}")
            st.write(f"📊 Rows: {len(df)}")

            if not {"x", "y"}.issubset(df.columns):
                st.warning("Missing required columns: 'x' and 'y'")
            elif st.button("Process Uploaded File"):
                with st.spinner("Processing uploaded file..."):
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                    res = requests.post("http://127.0.0.1:8000/upload-file", files=files)

                if res.status_code == 200:
                    result = res.json()
                    st.success(f"✅ Sum: {result['sum']}")
                    plot_uri = f"data:image/png;base64,{result['plot_base64']}"
                    st.image(plot_uri, caption="Scatter Plot", use_container_width=True)
                else:
                    st.error(f"❌ Error: {res.text}")

# 🌐 Fetch from URL Tab
with tab2:
    url_input = st.text_input("Enter URL to a CSV or JSON file")
    if url_input:
        df = None
        try:
            response = requests.get(url_input)
            if url_input.endswith(".csv"):
                df = pd.read_csv(io.StringIO(response.text))
            elif url_input.endswith(".json"):
                df = pd.read_json(io.StringIO(response.text))
            else:
                st.warning("Unsupported format. Use CSV or JSON.")
        except Exception as e:
            st.error(f"Failed to fetch or parse file: {e}")

        if df is not None:
            st.subheader("📄 Data Preview")
            st.dataframe(df)
            st.write(f"✅ Columns: {list(df.columns)}")
            st.write(f"📊 Rows: {len(df)}")

            if not {"x", "y"}.issubset(df.columns):
                st.warning("Missing required columns: 'x' and 'y'")
            elif st.button("Process Remote File"):
                with st.spinner("Processing remote file..."):
                    res = requests.post("http://127.0.0.1:8000/fetch-file", json={"url": url_input})

                if res.status_code == 200:
                    result = res.json()
                    st.success(f"✅ Sum: {result['sum']}")
                    plot_uri = f"data:image/png;base64,{result['plot_base64']}"
                    st.image(plot_uri, caption="Scatter Plot", use_container_width=True)
                else:
                    st.error(f"❌ Error: {res.text}")

# 📝 Manual Text Entry Tab
with tab3:
    sample = "x,y\n1,4\n2,5\n3,6"
    text_input = st.text_area("Paste CSV-style data", value=sample, height=150)
    if text_input:
        df = None
        try:
            df = pd.read_csv(io.StringIO(text_input.strip()))
            st.subheader("📄 Data Preview")
            st.dataframe(df)
            st.write(f"✅ Columns: {list(df.columns)}")
            st.write(f"📊 Rows: {len(df)}")
        except Exception as e:
            st.error(f"Failed to parse text input: {e}")

        if df is not None:
            if not {"x", "y"}.issubset(df.columns):
                st.warning("Missing required columns: 'x' and 'y'")
            elif st.button("Process Text Input"):
                with st.spinner("Processing pasted data..."):
                    res = requests.post("http://127.0.0.1:8000/manual-entry", json={"text": text_input})

                if res.status_code == 200:
                    result = res.json()
                    st.success(f"✅ Sum: {result['sum']}")
                    plot_uri = f"data:image/png;base64,{result['plot_base64']}"
                    st.image(plot_uri, caption="Scatter Plot", use_container_width=True)
                else:
                    st.error(f"❌ Error: {res.text}")
