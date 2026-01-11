"""FEXI Analysis for Jacopo's cohorts."""

import pandas as pd
import matplotlib.pyplot as plt
from utils import extract_data
from loading import load_all_dfs_jacopo


if __name__ == "__main__":
    all_dfs = load_all_dfs_jacopo()
    choose_slice = 2
    choose_field = "AXR av. [s^1]"
    axr_data_all = extract_data(
        dataframes=all_dfs, choose_slice=choose_slice, metric_column=choose_field
    )

    healthy_df = axr_data_all[axr_data_all["brain_region"] == "healthy"]
    tumor_df = axr_data_all[axr_data_all["brain_region"] == "tumor"]

    print("Healthy Data:")
    print(healthy_df.head())
    print("\nTumor Data:")
    print(tumor_df.head())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8), sharey=True)

    colors_healthy = plt.cm.get_cmap("Paired", len(healthy_df["animal_id"].unique()))
    colors_tumor = plt.cm.get_cmap("Set1", len(tumor_df["animal_id"].unique()))

    unique_animals_healthy = healthy_df["animal_id"].unique()
    for i, animal_id in enumerate(unique_animals_healthy):
        df_plot = healthy_df[healthy_df["animal_id"] == animal_id]
        ax1.plot(
            df_plot["Day"],
            df_plot[choose_field] * 10**3,
            marker="o",
            linestyle="-",
            color=colors_healthy(i),
            label=f"Animal {animal_id}",
        )

    ax1.set_title(f"AXR vs. Day for Healthy Tissue (Slice {choose_slice})")
    ax1.set_xlabel("Day", fontsize=12)
    ax1.set_ylabel(r"AXR av. [s$^{-1}$]")
    ax1.legend(title="Animal ID", bbox_to_anchor=(1.05, 1), loc="upper left")

    unique_animals_tumor = tumor_df["animal_id"].unique()
    for i, animal_id in enumerate(unique_animals_tumor):
        df_plot = tumor_df[tumor_df["animal_id"] == animal_id]
        ax2.plot(
            df_plot["Day"],
            df_plot[choose_field] * 10**3,
            marker="o",
            linestyle="-",
            color=colors_tumor(i),
            label=f"Animal {animal_id}",
        )

    ax2.set_title(f"AXR vs. Day for Tumor Tissue (Slice {choose_slice})")
    ax2.set_xlabel("Day")
    ax2.legend(title="Animal ID", bbox_to_anchor=(1.05, 1), loc="upper left")

    fig.tight_layout(rect=[0, 0, 0.9, 1])
    plt.show()
