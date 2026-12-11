#!/usr/bin/python3
import matplotlib.pyplot as plt

def read_file(path):
    lengths = []
    times = []
    with open(path, "r") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            parts = line.strip().replace(",", ".").split("\t")
            lengths.append(int(parts[0]))
            times.append(float(parts[1]))
    return lengths, times


rec_lengths, rec_times = read_file("benchmarc_rec.txt")
dp_lengths,  dp_times  = read_file("benchmarc_dp.txt")

fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(rec_lengths, rec_times, color="red",  linewidth=2.5, marker="o", label="Recursive")
ax.plot(dp_lengths,  dp_times,  color="blue", linewidth=2.5, marker="o", label="DP")

ax.set_yscale("log")
ax.set_xlim(2, 512)
ax.set_xscale("log")
ax.set_xticks([2, 4, 8,  12,16,  32, 64, 128, 256, 512])
ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())
ax.set_xlabel("Sequence Length", fontsize=12)
ax.set_ylabel("Time per alignment (µs)", fontsize=12)
ax.set_title("Recursive vs DP Needleman-Wunsch", fontsize=14, fontweight="bold")
ax.legend(fontsize=11)
ax.grid(True, which="major", linestyle="--", alpha=0.3)
ax.minorticks_off()

plt.tight_layout()
plt.savefig("benchmark_log_both.png", dpi=200, bbox_inches="tight")
print("Gespeichert als benchmark_log_both.png")