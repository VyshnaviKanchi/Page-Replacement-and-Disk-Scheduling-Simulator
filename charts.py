"""matplotlib chart builders shared by the Streamlit app and run_report.py."""
import matplotlib

matplotlib.use("Agg")  # works without a display; Streamlit's st.pyplot is fine with it
import matplotlib.pyplot as plt

COLORS = {"FIFO": "#1f77b4", "LRU": "#2ca02c", "Optimal": "#d62728",
          "FCFS": "#1f77b4", "SSTF": "#2ca02c", "SCAN": "#d62728"}


def _bar(ax, names, values, title, ylabel):
    bars = ax.bar(names, values, color=[COLORS.get(n, "#888") for n in names])
    ax.bar_label(bars, padding=2)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.margins(y=0.12)


def page_faults_bar(results):
    """Bar chart: total page faults per algorithm."""
    fig, ax = plt.subplots(figsize=(5, 3.5))
    _bar(ax, list(results), [r["faults"] for r in results.values()],
         "Page faults by algorithm", "Page faults")
    fig.tight_layout()
    return fig


def faults_vs_frames_line(table):
    """Line chart: page faults as the number of frames grows (shows Belady's anomaly)."""
    fig, ax = plt.subplots(figsize=(5.5, 3.5))
    for name, faults in table.items():
        ax.plot(range(1, len(faults) + 1), faults, marker="o", label=name,
                color=COLORS.get(name))
    ax.set_xlabel("Number of frames")
    ax.set_ylabel("Page faults")
    ax.set_title("Page faults vs number of frames")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig


def seek_bar(results):
    """Bar chart: total seek distance per disk scheduling algorithm."""
    fig, ax = plt.subplots(figsize=(5, 3.5))
    _bar(ax, list(results), [r["total"] for r in results.values()],
         "Total seek distance by algorithm", "Cylinders moved")
    fig.tight_layout()
    return fig


def head_path(result, disk_size=200):
    """Head position over time for one algorithm (x = cylinder, y = step)."""
    order = result["order"]
    fig, ax = plt.subplots(figsize=(5.5, 3.5))
    ax.plot(order, range(len(order)), marker="o", color=COLORS.get(result["name"].split()[0]))
    for step, cyl in enumerate(order):
        ax.annotate(str(cyl), (cyl, step), textcoords="offset points", xytext=(0, 6),
                    ha="center", fontsize=7)
    ax.set_xlim(-5, disk_size + 4)
    ax.invert_yaxis()
    ax.set_xlabel("Cylinder")
    ax.set_ylabel("Step")
    ax.set_title(f"{result['name']} head movement (total {result['total']})")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig
