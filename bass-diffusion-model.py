import matplotlib.pyplot as plt

# ─────────────────────────────────────────
# CONFIG — edit these defaults or let the
# CLI prompts override them at runtime
# ─────────────────────────────────────────
DEFAULT_MARKET  = 100000
DEFAULT_PERIODS = 12

SCENARIOS = [
    {"label": "Viral Launch (high p, high q)",   "p": 0.03,  "q": 0.4,  "color": "#E24B4A"},
    {"label": "Word of Mouth (low p, high q)",   "p": 0.001, "q": 0.4,  "color": "#378ADD"},
    {"label": "Slow Burn (low p, low q)",         "p": 0.013, "q": 0.1,  "color": "#1D9E75"},
]


# ─────────────────────────────────────────
# CORE MODEL
# ─────────────────────────────────────────
def bass_model(total_market, p, q, periods):
    adopted = 0
    results = []
    for _ in range(periods):
        new_adopters = (p + q * (adopted / total_market)) * (total_market - adopted)
        adopted += new_adopters
        results.append(adopted)
    return results


# ─────────────────────────────────────────
# CLI INPUTS
# ─────────────────────────────────────────
def get_inputs():
    print("\n── Bass Diffusion Model Simulator ──\n")
    print("Press Enter to use the default value shown in brackets.\n")

    print("[Default values]")
    total_market = input(f"  Total addressable users [{DEFAULT_MARKET}]: ").strip()
    total_market = int(total_market) if total_market else DEFAULT_MARKET

    periods = input(f"  Weeks to simulate [{DEFAULT_PERIODS}]: ").strip()
    periods = int(periods) if periods else DEFAULT_PERIODS

    print("\n  Custom scenario (your actual product):")
    p = input("    Innovation coefficient p [0.013]: ").strip()
    p = float(p) if p else 0.013

    q = input("    Imitation coefficient  q [0.4]: ").strip()
    q = float(q) if q else 0.4

    print("\n  Where are you now? (optional — press Enter to skip)")
    current_week = input("    Weeks since launch: ").strip()
    current_users = input("    Users adopted so far: ").strip()

    current = None
    if current_week and current_users:
        current = (int(current_week), int(current_users))

    return total_market, periods, p, q, current


# ─────────────────────────────────────────
# CHART
# ─────────────────────────────────────────
def plot(total_market, periods, p, q, current):
    weeks = list(range(periods))
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#F9F9F8")

    # ── preset scenarios ──
    for scenario in SCENARIOS:
        results = bass_model(total_market, scenario["p"], scenario["q"], periods)
        ax.plot(weeks, results,
                label=f"{scenario['label']}  (p={scenario['p']}, q={scenario['q']})",
                color=scenario["color"],
                linewidth=2,
                linestyle="--",
                alpha=0.6)

    # ── your custom curve ──
    custom = bass_model(total_market, p, q, periods)
    ax.plot(weeks, custom,
            label=f"Your scenario  (p={p}, q={q})",
            color="#2C2C2A",
            linewidth=3)

    # ── inflection point (peak growth week) ──
    new_per_week = [custom[0]] + [custom[i] - custom[i-1] for i in range(1, periods)]
    peak_week = new_per_week.index(max(new_per_week))
    ax.axvline(x=peak_week, color="#2C2C2A", linewidth=1, linestyle=":", alpha=0.5)
    ax.text(peak_week + 0.5, total_market * 0.05,
            f"Peak growth\nweek {peak_week}",
            fontsize=8, color="#2C2C2A", alpha=0.7)

    # ── where are we now marker ──
    if current:
        cw, cu = current
        predicted_at_cw = custom[min(cw, periods - 1)]
        ax.scatter([cw], [cu], color="#E24B4A", s=120, zorder=5, label="Where you are now")
        ax.scatter([cw], [predicted_at_cw], color="#378ADD", s=120, zorder=5,
                   marker="^", label=f"Model predicted: {int(predicted_at_cw):,}")

        # line connecting actual vs predicted
        ax.plot([cw, cw], [cu, predicted_at_cw], color="#888780", linewidth=1, linestyle="--")

        delta = cu - predicted_at_cw
        status = "ahead of" if delta > 0 else "behind"
        ax.text(cw + 0.5, (cu + predicted_at_cw) / 2,
                f"{abs(int(delta)):,} users\n{status} model",
                fontsize=8, color="#444441")

    # ── formatting ──
    ax.set_xlabel("Week", fontsize=11, color="#444441")
    ax.set_ylabel("Total Users Adopted", fontsize=11, color="#444441")
    ax.set_title("Feature Adoption Simulator  —  Bass Diffusion Model", fontsize=14,
                 fontweight="bold", color="#2C2C2A", pad=16)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{int(x):,}"))
    ax.set_xlim(0, periods - 1)
    ax.set_ylim(0, total_market * 1.05)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#D3D1C7")
    ax.spines["bottom"].set_color("#D3D1C7")
    ax.tick_params(colors="#444441")
    ax.legend(fontsize=9, framealpha=0.9, loc="center right")

    plt.tight_layout()

    # ── summary to terminal ──
    print("\n── Your Scenario Summary ──\n")
    print(f"  Total market:     {total_market:,} users")
    print(f"  Peak growth week: week {peak_week}  ({int(max(new_per_week)):,} new users that week)")
    print(f"  50% adoption by:  week {next((i for i, v in enumerate(custom) if v >= total_market * 0.5), 'beyond simulation window')}")
    print(f"  90% adoption by:  week {next((i for i, v in enumerate(custom) if v >= total_market * 0.9), 'beyond simulation window')}")
    if current:
        print(f"\n  At week {current[0]}:")
        print(f"    Actual users:    {current[1]:,}")
        print(f"    Model predicted: {int(predicted_at_cw):,}")
        print(f"    Status:          {abs(int(delta)):,} users {status} the model")
    print()

    plt.show()


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
if __name__ == "__main__":
    total_market, periods, p, q, current = get_inputs()
    plot(total_market, periods, p, q, current)
