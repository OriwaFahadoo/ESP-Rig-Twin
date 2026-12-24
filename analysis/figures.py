"""Draw the figures from results/*.csv:  python -m analysis.figures"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.patches import Patch

OUT = Path(__file__).parents[1] / "results"
COLORS = {"act on every warning": "#0072B2", "selective": "#00785A", "wait": "#B34700"}
LETTER = {"act on every warning": "A", "selective": "S", "wait": "W"}
NOTE = "Uncalibrated inputs. Mean of 100 paired runs over 9 years."
plt.rcParams.update({
    "figure.facecolor": "#FFFFFF", "axes.edgecolor": "#333333", "axes.labelcolor": "#222222",
    "text.color": "#222222", "xtick.color": "#333333", "ytick.color": "#333333",
    "grid.color": "#D9DDE2", "grid.linewidth": 0.6, "lines.linewidth": 1.8,
    "font.family": "serif", "font.size": 10, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False,
    "savefig.dpi": 300, "savefig.bbox": "tight",
})


def read(name):
    with open(OUT / name) as f:
        return list(csv.DictReader(f))


def note(fig):
    fig.text(0.5, -0.03, NOTE, ha="center", fontsize=8.5, color="#555555")


def pale(colour, share=0.72):
    rgb = np.array(to_rgb(colour))
    return tuple(rgb + (1 - rgb) * share)


def decision_map():
    """Top: the base case, drilling before warnings. Bottom: warnings before drilling."""
    rows = read("decision_map.csv")
    fa = sorted({float(r["false_alarms_per_pump_year"]) for r in rows})
    days = sorted({float(r["warning_days"]) for r in rows})
    fig, axes = plt.subplots(2, 2, figsize=(10, 9), sharex=True, sharey=True)
    for line, first in zip(axes, ("drilling", "warned wells")):
        for ax, kind, title in zip(line, ("clocks", "random"), ("pumps wear out", "pumps fail at random")):
            for r in rows:
                if r["failures"] != kind or r["served_first"] != first:
                    continue
                i, j = fa.index(float(r["false_alarms_per_pump_year"])), days.index(float(r["warning_days"]))
                tied, best = r["verdict"].split(" = "), r["cheapest"]
                saves = {"wait": 0.0, "act on every warning": float(r["act_saves_musd"]),
                         "selective": float(r["selective_saves_musd"])}[best]
                clear = len(tied) == 1
                ax.add_patch(plt.Rectangle((i, j), 0.97, 0.96,
                                           color=COLORS[best] if clear else pale(COLORS[best])))
                overload = "*" if first != "drilling" and float(r["rig_use_act"]) > 0.95 else ""
                ax.text(i + 0.485, j + 0.48, f"{saves:.0f}{overload}\n" + ("all tied" if len(tied) == 3
                                                                  else " = ".join(LETTER[t] for t in tied)),
                        ha="center", va="center", color="white" if clear else "#222222", fontsize=10)
            order = "drilling before warnings" if first == "drilling" else "warnings before drilling"
            ax.set(xlim=(0, len(fa)), ylim=(0, len(days)),
                   title=f"{order[0].upper() + order[1:]}, {title}",
                   xticks=np.arange(len(fa)) + 0.5, xticklabels=[f"{f:g}" for f in fa],
                   yticks=np.arange(len(days)) + 0.5, yticklabels=[f"{d:g}" for d in days])
            ax.tick_params(length=0)
            ax.spines[:].set_visible(False)
        line[0].set_ylabel("Warning time (days)")
    for ax in axes[1]:
        ax.set_xlabel("False alarms per pump per year")
    fig.legend(handles=[Patch(color=c, label=f"{LETTER[k]}: {k}") for k, c in COLORS.items()]
               + [Patch(color="#D9DDE2", label="Pale: rules named in the cell are tied")],
               loc="upper center", ncol=4, bbox_to_anchor=(0.5, 0.97))
    fig.text(0.5, 0.045, "Number: million USD saved by the cheapest rule, compared with waiting. "
             "* Acting on every warning would overload the rig.", ha="center", fontsize=9,
             color="#555555")
    fig.text(0.5, 0.02, NOTE, ha="center", fontsize=9, color="#555555")
    fig.savefig(OUT / "decision_map.png")


def rig_rules():
    """How the rig's own rules change the value of acting on every warning."""
    rows = [r for r in read("rig_rules.csv") if r["warning_times"] == "uneven"]
    series = [("drilling", "yes", "Drilling first, warnings run out (base case)", "#0072B2", "o", "-"),
              ("drilling", "no", "Drilling first, warnings never run out", "#56B4E9", "s", "--"),
              ("warned wells", "yes", "Warnings first, warnings run out", "#E69F00", "^", "--"),
              ("warned wells", "no", "Warnings first, never run out (first version)", "#D55E00", "D", "-")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, kind, title in zip(axes, ("clocks", "random"), ("Pumps wear out", "Pumps fail at random")):
        for first, ends, label, colour, mark, style in series:
            part = [r for r in rows if (r["failures"], r["served_first"], r["warnings_run_out"]) == (kind, first, ends)]
            x, y, ci, use = (np.array([float(r[k]) for r in part]) for k in
                             ("false_alarms_per_pump_year", "act_saves_musd", "act_ci95", "rig_use_act"))
            # Drilling first gives a steady saving even on a full rig (results/run_length.csv)
            ok = (use <= 0.95) | (first == "drilling")
            ax.errorbar(x[ok], y[ok], ci[ok], color=colour, marker=mark, ls=style, capsize=3, label=label)
            if not ok.all():        # no amount is given for an overloaded rig
                k = int(ok.sum())
                ax.plot(x[k] + (0.006 if ends == "yes" else -0.006), -130, marker="v", color=colour, ms=9)
        ax.axhline(0, color="#333333", lw=1)
        ax.grid(axis="y")
        ax.set(title=title, xlabel="False alarms per pump per year", xticks=x, ylim=(-160, 480))
    axes[0].set_ylabel("Saving from acting on every\nwarning (million USD)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.13))
    fig.text(0.5, -0.09, "Triangle: from here on the rig is overloaded and the result worsens the longer we simulate, "
             "so no amount is given. Warnings come about 60 days ahead.", ha="center", fontsize=9, color="#555555")
    fig.tight_layout()
    note(fig)
    fig.savefig(OUT / "rig_rules.png")


def false_alarm_or_busy_rig():
    rows = read("false_alarm_or_busy_rig.csv")
    series = [("act_saves_no_false_alarms", "No false alarms", "#333333", "--"),
              ("act_saves_if_false_alarms_need_no_rig", "False alarms waste pumps, not rig time", "#E69F00", "-"),
              ("act_saves_if_wasted_pumps_were_free", "False alarms waste rig time, pumps free", "#56B4E9", "-"),
              ("act_saves", "Both (what happens in the model)", "#D55E00", "-")]
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.8), sharey=True)
    for ax, wells in zip(axes, ("0", "1", "2")):
        part = [r for r in rows if r["new_wells_per_year"] == wells]
        x = [float(r["false_alarms_per_pump_year"]) for r in part]
        for key, label, colour, style in series:
            y, ci = (np.array([float(r[k]) for r in part]) for k in (key, key + "_ci95"))
            ax.plot(x, y, style, marker="o", color=colour, label=label)
            ax.fill_between(x, y - ci, y + ci, color=colour, alpha=0.15, lw=0)
        ax.axhline(0, color="#333333", lw=1)
        ax.grid(axis="y")
        ax.set(title=f"{wells} new wells a year\nrig {float(part[0]['rig_use_wait']):.0%} busy when waiting",
               xlabel="False alarms per pump per year", xticks=x)
    axes[0].set_ylabel("Saving from acting on every\nwarning (million USD)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.16))
    fig.tight_layout()
    note(fig)
    fig.savefig(OUT / "false_alarm_or_busy_rig.png")


def waiting_time():
    rows = read("waiting_time.csv")
    fig, ax = plt.subplots(figsize=(6, 3.8))
    for c, colour, label in (("1", "#0072B2", "New wells drilled one at a time"),
                             ("4", "#D55E00", "New wells drilled four at a time")):
        part = [r for r in rows if r["wells_per_campaign"] == c]
        ax.errorbar([float(r["planning_days"]) for r in part], [float(r["wait_days"]) for r in part],
                    [float(r["ci95"]) for r in part], marker="o", color=colour, label=label, capsize=3)
    ax.axhline(90, color="#333333", ls="--", lw=1)
    ax.text(0, 92, "Operator's estimate, about 3 months", fontsize=9, va="bottom")
    ax.set(xlabel="Planning and parts before a pump job can start (days)", ylabel="Average wait for the rig (days)",
           ylim=(0, 135), xticks=(0, 30, 60))
    ax.grid(axis="y")
    ax.legend(loc="lower right")
    note(fig)
    fig.savefig(OUT / "waiting_time.png")


def selectivity_scale():
    rows = read("selectivity_scale.csv")
    keys = [k for k in rows[0] if k.startswith("saves_at_")]
    ticks = [k.removeprefix("saves_at_") for k in keys] + ["wait"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    shades = {"0.03": ("#0072B2", "o"), "0.1": ("#009E73", "s"), "0.2": ("#E69F00", "^"),
              "0.3": ("#D55E00", "D"), "0.5": ("#CC79A7", "v")}
    for ax, kind, title in zip(axes, ("clocks", "random"),
                               ("Pumps that wear out (failure clocks)", "Pumps that fail at random")):
        for r in rows:
            f = r["false_alarms_per_pump_year"]
            if r["failures"] == kind and r["warning_days"] == "60" and f in shades:
                ax.plot(range(len(ticks)), [float(r[k]) for k in keys] + [0], color=shades[f][0],
                        marker=shades[f][1], label=f)
        ax.axhline(0, color="#333333", lw=1)
        ax.axvline(ticks.index("1"), color="#999999", lw=1, ls=":")
        ax.set(title=title, ylim=(-160, 480), xlabel="Selectivity (0 = act on every warning)",
               xticks=range(len(ticks)), xticklabels=ticks)
        ax.grid(axis="y")
    axes[0].text(ticks.index("1") + 0.08, 440, "fixed break-even rule", fontsize=8.5, color="#555555")
    axes[0].set_ylabel("Saving compared with waiting (million USD)")
    fig.legend(*axes[1].get_legend_handles_labels(), title="False alarms per pump per year",
               loc="upper center", ncol=5, bbox_to_anchor=(0.5, 1.12))
    fig.text(0.5, -0.09, "Warnings come about 60 days ahead. Drilling goes before warnings, and warnings run out.",
             ha="center", fontsize=8.5, color="#555555")
    note(fig)
    fig.savefig(OUT / "selectivity_scale.png")


def backup_pumps():
    rows = [r for r in read("backup_pumps.csv") if r["second_pump_life_share"] == "1.0"]
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for k, (key, ci, label, colour) in enumerate((
            ("saves_backup_only", "backup_only_ci95", "Wait for failure", "#D55E00"),
            ("saves_backup_and_act", "backup_and_act_ci95", "Act on warnings (60% caught, 0.1 false alarms)", "#0072B2"),
            ("saves_backup_and_perfect_warnings", "backup_and_perfect_warnings_ci95", "Act on perfect warnings", "#009E73"))):
        ax.bar(np.arange(len(rows)) + (k - 1) * 0.27, [float(r[key]) for r in rows], 0.25,
               yerr=[float(r[ci]) for r in rows], color=colour, label=label, error_kw={"lw": 1})
    ax.set(xticks=range(len(rows)), xticklabels=[f"{r['backup_wells']} of 50" for r in rows],
           xlabel="Wells with a backup pump", ylabel="Saving compared with no backup\nand waiting (million USD)")
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", fontsize=9)
    fig.text(0.5, -0.09, "The extra price of a backup pump is not included.", ha="center", fontsize=8.5,
             color="#555555")
    note(fig)
    fig.savefig(OUT / "backup_pumps.png")


if __name__ == "__main__":
    for draw in (decision_map, rig_rules, false_alarm_or_busy_rig, waiting_time, selectivity_scale, backup_pumps):
        draw()
