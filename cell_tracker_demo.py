import streamlit as st
import pandas as pd
from datetime import datetime
import os

CAMERA_AVAILABLE = False

try:
    import cv2
    import numpy as np
    from pyzbar.pyzbar import decode
    CAMERA_AVAILABLE = True
except Exception:
    CAMERA_AVAILABLE = False

st.set_page_config(page_title="PolyJoule Cell Tracker", layout="wide")

FILE_NAME = "cell_tracking_data.csv"

# ---------- SAMPLE APPROVED HISTORY ----------
def get_sample_history():
    return [
        {
            "barcode": "ERC20046",
            "requestor": "KN",
            "purpose": "Outgassing and bulging",
            "comment": "Shorted",
            "outcome": "Shorted",
            "test_performance": "Formation test 1",
            "time": "2026-03-27 09:00:00",
            "approval_status": "Approved",
            "approval_comment": "Historical approved record",
            "approver_email": ""
        },
        {
            "barcode": "ERC20051",
            "requestor": "KN",
            "purpose": "Outgassing and bulging",
            "comment": "Minimum 6 hours under at 80C under continuous vacuum",
            "outcome": "Under Test",
            "test_performance": "Formation test 2",
            "time": "2026-03-27 09:05:00",
            "approval_status": "Approved",
            "approval_comment": "Historical approved record",
            "approver_email": ""
        },
        {
            "barcode": "ERC20202",
            "requestor": "KN",
            "purpose": "Outgassing and bulging",
            "comment": "Minimum 6 hours under at 80C under continuous vacuum",
            "outcome": "Under Test",
            "test_performance": "Formation test 3",
            "time": "2026-03-27 09:10:00",
            "approval_status": "Approved",
            "approval_comment": "Historical approved record",
            "approver_email": ""
        },
        {
            "barcode": "ERC20050",
            "requestor": "KN",
            "purpose": "Outgassing and bulging",
            "comment": "Fill in 15 minutes and put under vacuum for 30 minutes in filling chamber",
            "outcome": "Under Test",
            "test_performance": "Formation test 4",
            "time": "2026-03-27 09:15:00",
            "approval_status": "Approved",
            "approval_comment": "Historical approved record",
            "approver_email": ""
        },
        {
            "barcode": "ERC20203",
            "requestor": "KN",
            "purpose": "Outgassing and bulging",
            "comment": "Fill in 15 minutes and put under vacuum for 30 minutes in filling chamber",
            "outcome": "Under Test",
            "test_performance": "Formation test 5",
            "time": "2026-03-27 09:20:00",
            "approval_status": "Approved",
            "approval_comment": "Historical approved record",
            "approver_email": ""
        },
        {
            "barcode": "ERC20200",
            "requestor": "EP",
            "purpose": "Observe gas production",
            "comment": "",
            "outcome": "",
            "test_performance": "",
            "time": "2026-03-27 09:25:00",
            "approval_status": "Approved",
            "approval_comment": "Historical approved record",
            "approver_email": ""
        },
        {
            "barcode": "ERC20053",
            "requestor": "KN",
            "purpose": "UNDRY with current gas collection setup",
            "comment": "",
            "outcome": "",
            "test_performance": "",
            "time": "2026-03-27 09:30:00",
            "approval_status": "Approved",
            "approval_comment": "Historical approved record",
            "approver_email": ""
        }
    ]


# ---------- HELPERS ----------
def load_data():
    if os.path.exists(FILE_NAME):
        return pd.read_csv(FILE_NAME)
    df = pd.DataFrame(get_sample_history())
    df.to_csv(FILE_NAME, index=False)
    return df

def save_data(df):
    df.to_csv(FILE_NAME, index=False)

def decode_barcode_from_image(uploaded_image):
    if uploaded_image is None:
        return None

    file_bytes = np.asarray(bytearray(uploaded_image.read()), dtype=np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if image is None:
        return None

    decoded_objects = decode(image)
    if decoded_objects:
        return decoded_objects[0].data.decode("utf-8")
    return None


# ---------- STYLING ----------
st.markdown("""
<style>
.block-container {
    padding-top: 1.2rem;
}
.pj-header {
    background: linear-gradient(90deg, #111133 0%, #1d1d5c 100%);
    padding: 20px 24px;
    border-radius: 14px;
    color: white;
    margin-bottom: 20px;
}
.pj-sub {
    color: #d9def5;
    margin-top: 6px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="pj-header">
    <h1 style="margin:0;">POLYJOULE Cell Tracker</h1>
    <div class="pj-sub">History + request workflow prototype</div>
</div>
""", unsafe_allow_html=True)

df = load_data()

tab1, tab2, tab3 = st.tabs(["Request Cell", "Pending Requests", "History"])

# ---------- REQUEST TAB ----------
with tab1:
    st.subheader("Request a Cell")

    st.write("You can either scan a barcode with the camera or type it manually.")

    barcode_mode = st.radio(
        "Barcode Entry Method",
        ["Manual Input", "Camera Scan"],
        horizontal=True
    )

    scanned_barcode = ""

    if barcode_mode == "Camera Scan":
        camera_image = st.camera_input("Take a photo of the barcode")
        if camera_image is not None:
            scanned_barcode = decode_barcode_from_image(camera_image)
            if scanned_barcode:
                st.success(f"Scanned barcode: {scanned_barcode}")
            else:
                st.warning("Could not read a barcode from the image. You can retake the photo or switch to manual input.")

    with st.form("request_form"):
        col1, col2 = st.columns(2)

        with col1:
            if scanned_barcode:
                barcode = st.text_input("Barcode", value=scanned_barcode)
            else:
                barcode = st.text_input("Barcode")

            requestor = st.text_input("Requested By")
            purpose = st.text_input("Purpose")

        with col2:
            comment = st.text_area("Reason / Comment")
            approver_email = st.text_input("Approver Email")

        submitted = st.form_submit_button("Submit Request")

        if submitted:
            if barcode.strip() and requestor.strip() and purpose.strip():
                new_row = {
                    "barcode": barcode.strip(),
                    "requestor": requestor.strip(),
                    "purpose": purpose.strip(),
                    "comment": comment.strip(),
                    "outcome": "Requested",
                    "test_performance": "",
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "approval_status": "Pending",
                    "approval_comment": "",
                    "approver_email": approver_email.strip()
                }

                df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                save_data(df)

                st.success("Request submitted.")
                st.warning("Email sending is not connected yet. The request is saved and shows in Pending Requests.")
            else:
                st.error("Please fill Barcode, Requested By, and Purpose.")

# ---------- PENDING TAB ----------
with tab2:
    st.subheader("Pending Requests")

    pending_df = df[df["approval_status"] == "Pending"]

    if pending_df.empty:
        st.info("No pending requests.")
    else:
        st.dataframe(
            pending_df[[
                "barcode", "requestor", "purpose", "comment",
                "time", "approver_email", "approval_status"
            ]],
            use_container_width=True
        )

        st.markdown("### Approve or Reject")
        for idx in pending_df.index:
            row = pending_df.loc[idx]

            st.markdown(f"""
**Barcode:** {row['barcode']}  
**Requested By:** {row['requestor']}  
**Purpose:** {row['purpose']}  
**Reason / Comment:** {row['comment']}  
**Submitted At:** {row['time']}  
**Approver Email:** {row['approver_email']}
""")

            approval_comment = st.text_input(
                f"Approval comment for {row['barcode']}",
                key=f"approval_comment_{idx}"
            )

            c1, c2 = st.columns(2)

            if c1.button(f"Approve {row['barcode']}", key=f"approve_{idx}"):
                df.at[idx, "approval_status"] = "Approved"
                df.at[idx, "approval_comment"] = approval_comment if approval_comment else "Approved"
                df.at[idx, "outcome"] = "Approved for Use"
                save_data(df)
                st.success(f"{row['barcode']} approved.")
                st.rerun()

            if c2.button(f"Reject {row['barcode']}", key=f"reject_{idx}"):
                df.at[idx, "approval_status"] = "Rejected"
                df.at[idx, "approval_comment"] = approval_comment if approval_comment else "Rejected"
                df.at[idx, "outcome"] = "Rejected"
                save_data(df)
                st.error(f"{row['barcode']} rejected.")
                st.rerun()

            st.markdown("---")

# ---------- HISTORY TAB ----------
with tab3:
    st.subheader("Cell History")

    col_a, col_b = st.columns([3, 1])

    with col_a:
        search_barcode = st.text_input("Search Barcode in History")

    with col_b:
        if st.button("Load Sample History"):
            sample_df = pd.DataFrame(get_sample_history())
            non_history = df[df["approval_comment"] != "Historical approved record"].copy()
            df = pd.concat([sample_df, non_history], ignore_index=True)
            save_data(df)
            st.success("Sample history loaded.")
            st.rerun()

    approved_history = df[df["approval_status"] == "Approved"].copy()

    if search_barcode.strip():
        approved_history = approved_history[
            approved_history["barcode"].astype(str).str.contains(search_barcode.strip(), case=False, na=False)
        ]

    st.dataframe(
        approved_history[[
            "barcode",
            "requestor",
            "purpose",
            "comment",
            "outcome",
            "test_performance",
            "time",
            "approval_status",
            "approval_comment"
        ]],
        use_container_width=True
    )

    st.subheader("Quick Insights")
    c1, c2, c3 = st.columns(3)
    c1.metric("Approved History Records", len(df[df["approval_status"] == "Approved"]))
    c2.metric("Pending Requests", len(df[df["approval_status"] == "Pending"]))
    c3.metric("Rejected Requests", len(df[df["approval_status"] == "Rejected"]))