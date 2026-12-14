"""Streamlit UI.  Run with:  streamlit run app.py"""
import pandas as pd
import streamlit as st

import charts
import disk_scheduling as ds
import generators as gen
import page_replacement as pr

st.set_page_config(page_title="OS Simulator", layout="wide")
st.title("Page Replacement and Disk Scheduling Simulator")

tab_pages, tab_disk = st.tabs(["Page replacement", "Disk scheduling"])


def steps_table(result, frames):
    """Step-by-step table: one row per reference."""
    rows = []
    for i, s in enumerate(result["steps"], start=1):
        row = {"Step": i, "Ref": s["ref"]}
        for f in range(frames):
            row[f"Frame {f + 1}"] = s["frames"][f] if f < len(s["frames"]) else "-"
        row["Result"] = "HIT" if s["hit"] else "FAULT"
        row["Evicted"] = "-" if s["evicted"] is None else s["evicted"]
        rows.append(row)
    return pd.DataFrame(rows).set_index("Step")


def highlight(row):
    colour = "#d4edda" if row["Result"] == "HIT" else "#f8d7da"
    return [f"background-color: {colour}; color: #111"] * len(row)


# ---------------------------------------------------------------- page replacement
with tab_pages:
    st.subheader("Input")
    c1, c2 = st.columns([2, 1])
    with c1:
        mode = st.radio("Reference string source",
                        ["Textbook example", "Random", "Random with locality", "Custom"],
                        horizontal=True)
    with c2:
        frames = st.number_input("Number of frames", 1, 10, 3)

    if mode == "Textbook example":
        refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
    elif mode == "Custom":
        text = st.text_input("Reference string (spaces or commas)", "1 2 3 4 1 2 5 1 2 3 4 5")
        try:
            refs = gen.parse_int_list(text)
        except ValueError:
            st.error("Enter whole numbers separated by spaces or commas.")
            refs = []
    else:
        g1, g2, g3 = st.columns(3)
        length = g1.number_input("Length", 5, 100, 30)
        pages = g2.number_input("Distinct pages", 2, 20, 8)
        seed = g3.number_input("Seed", 0, 9999, 42)
        make = gen.random_reference_string if mode == "Random" else gen.locality_reference_string
        refs = make(length, pages, seed)

    if refs:
        st.write("**Reference string:**", " ".join(map(str, refs)))
        results = pr.run_all(refs, frames)

        st.subheader("Comparison")
        summary = pd.DataFrame(
            {"Page faults": [r["faults"] for r in results.values()],
             "Hits": [r["hits"] for r in results.values()],
             "Hit ratio": [f"{r['hits'] / len(refs):.0%}" for r in results.values()]},
            index=list(results))
        left, mid, right = st.columns([1, 1, 1])
        left.dataframe(summary)
        mid.pyplot(charts.page_faults_bar(results))
        right.pyplot(charts.faults_vs_frames_line(pr.faults_vs_frames(refs, 8)))

        st.subheader("Step-by-step")
        for name, r in results.items():
            with st.expander(f"{name}: {r['faults']} faults", expanded=(name == "FIFO")):
                st.dataframe(steps_table(r, frames).style.apply(highlight, axis=1),
                             use_container_width=True)

# ---------------------------------------------------------------- disk scheduling
with tab_disk:
    st.subheader("Input")
    d1, d2, d3 = st.columns(3)
    disk_size = d1.number_input("Disk size (cylinders)", 10, 1000, 200)
    head = d2.number_input("Initial head position", 0, disk_size - 1, 53)
    direction = d3.radio("SCAN direction", ["up", "down"], horizontal=True)

    dmode = st.radio("Request queue source", ["Textbook example", "Random", "Custom"],
                     horizontal=True)
    if dmode == "Textbook example":
        reqs = [98, 183, 37, 122, 14, 124, 65, 67]
    elif dmode == "Custom":
        try:
            reqs = gen.parse_int_list(st.text_input("Requests", "98 183 37 122 14 124 65 67"))
        except ValueError:
            st.error("Enter whole numbers separated by spaces or commas.")
            reqs = []
    else:
        k1, k2 = st.columns(2)
        count = k1.number_input("Number of requests", 3, 50, 10)
        seed = k2.number_input("Seed ", 0, 9999, 7)
        reqs = gen.random_disk_requests(count, disk_size, seed)

    if reqs and all(0 <= r < disk_size for r in reqs):
        st.write("**Request queue:**", " ".join(map(str, reqs)), f"  |  head = {head}")
        dres = ds.run_all(reqs, head, disk_size, direction)

        st.subheader("Comparison")
        left, right = st.columns(2)
        left.dataframe(pd.DataFrame({"Total seek distance": [r["total"] for r in dres.values()]},
                                    index=list(dres)))
        right.pyplot(charts.seek_bar(dres))

        st.subheader("Head movement")
        cols = st.columns(3)
        for col, r in zip(cols, dres.values()):
            col.pyplot(charts.head_path(r, disk_size))
            col.caption("Order: " + " → ".join(map(str, r["order"])))
    elif reqs:
        st.error(f"All requests must be between 0 and {disk_size - 1}.")

st.divider()
st.caption("Optimal needs future knowledge so it is only a benchmark. "
           "SSTF can starve far-away requests. SCAN is fairer but travels to the disk end.")
