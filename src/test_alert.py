from datetime import datetime, timedelta, timezone

import streamlit as st

IST = timezone(timedelta(hours=5, minutes=30))


def show_test_alert(results):
    if not st.button("Send Test Alert", key="test_alert"):
        return

    red = [r for r in results if r["level"] == "Red"]
    names = ", ".join(r["name"] for r in red)
    stamp = datetime.now(IST).strftime("%d %b %Y, %I:%M:%S %p IST")

    if red:
        toast = ("Test SMS/Telegram alert simulated (nothing sent) "
                 f"for authorities & residents: {names}")
        source = "simulated" if any(r["source"] == "Simulated" for r in red) else "live model"
        message = (f"[TEST ONLY] High demo flood risk in {names}. "
                   f"Avoid underpasses and low-lying roads. Rain data: {source}.")
    else:
        toast = "No critical RED zones active. Precautionary advisory test alert logged."
        message = "[TEST ONLY] No area is RED in this demo. Check for updates during rain."
        if any(r["index"] is None for r in results):
            message += " Some areas have no data."

    st.toast(toast, icon="🚨" if red else "ℹ️")
    with st.expander("Mock message preview", expanded=True):
        st.info(message)
        st.caption(f"{stamp}. No real message was sent.")