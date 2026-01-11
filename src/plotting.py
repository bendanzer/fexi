"""Plot lots of AXR stuff"""

import matplotlib.pyplot as plt
import pandas as pd


def plot_subplot(ax, df, metric_field, title, y_label, y_multiplier, color_map):
    """
    Plots a single subplot from a given DataFrame.

    This is a helper function to avoid code duplication in the main plotting function.
    It automatically handles labels and plotting parameters.
    """
    for animal_id in df["animal_id"].unique():
        df_plot = df[df["animal_id"] == animal_id]

        if "best_slice" in df_plot.columns:
            label_text = f"Animal {animal_id} (Slice {df_plot['best_slice'].iloc[0]})"
        else:
            label_text = f"Animal {animal_id}"

        ax.plot(
            df_plot["Day"],
            df_plot[metric_field] * y_multiplier,
            marker="o",
            linestyle="-",
            color=color_map[animal_id],
            label=label_text,
        )
    ax.set_title(title, fontsize=16)
    ax.set_xlabel("Day", fontsize=12)
    ax.set_ylabel(y_label, fontsize=12)
    ax.grid(True, linestyle="--", alpha=0.6)


def plot_axr_comparison(
    healthy_df: pd.DataFrame,
    tumor_df: pd.DataFrame,
    axr_field: str,
    adc_field: str,
    axr_y_multiplier: int = 1,
    adc_y_multiplier: int = 1,
    ymax=None,
):
    """
    Creates a 2x2 plot comparing AXR and ADC vs. Day for healthy and tumor tissue.

    Each line represents a single animal, and colors are consistent across all subplots.
    The legend is unified and placed outside the plots.

    Args:
        healthy_df: DataFrame containing healthy tissue data.
        tumor_df: DataFrame containing tumor tissue data.
        axr_field: The column name of the AXR metric being plotted.
        adc_field: The column name of the ADC metric being plotted.
        ymax: Optional y-axis limit for all plots.
    """
    fig, axes = plt.subplots(2, 2, figsize=(8, 5), sharex=True)

    all_unique_animals = pd.concat(
        [healthy_df["animal_id"], tumor_df["animal_id"]]
    ).unique()
    colormap = plt.cm.get_cmap("tab20", len(all_unique_animals))
    color_map = {
        animal_id: colormap(i) for i, animal_id in enumerate(all_unique_animals)
    }

    axr_y_label = r"AXR [s$^{-1}$] (x10$^{-3}$)"
    adc_y_label = r"ADC [10$^4$ mm$^2$ s$^{-1}$]"

    plot_subplot(
        axes[0, 0],
        healthy_df,
        axr_field,
        "AXR Healthy Tissue",
        axr_y_label,
        axr_y_multiplier,
        color_map=color_map,
    )
    plot_subplot(
        axes[0, 1],
        tumor_df,
        axr_field,
        "AXR Tumor Tissue",
        axr_y_label,
        axr_y_multiplier,
        color_map=color_map,
    )
    plot_subplot(
        axes[1, 0],
        healthy_df,
        adc_field,
        "ADC Healthy Tissue",
        adc_y_label,
        adc_y_multiplier,
        color_map=color_map,
    )
    plot_subplot(
        axes[1, 1],
        tumor_df,
        adc_field,
        "ADC Tumor Tissue",
        adc_y_label,
        adc_y_multiplier,
        color_map=color_map,
    )

    # Apply y-axis limit if specified
    if ymax is not None:
        for ax in axes.flatten():
            ax.set_ylim(0, ymax)

    fig.suptitle(f"Comparison of AXR and ADC vs. Day", fontsize=12, y=1.00)

    # Get handles and labels from the first two subplots (first row)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    handles2, labels2 = axes[0, 1].get_legend_handles_labels()

    # Combine handles and labels to create a single legend for the figure
    fig.legend(
        handles,
        labels,
        title="Animal ID & Best Slice",
        bbox_to_anchor=(1, 1),
        loc="upper left",
        bbox_transform=fig.transFigure,
    )

    fig.tight_layout()

    plt.show()


# def plot_ben_data(
#     healthy_df: pd.DataFrame,
#     treated_df: pd.DataFrame,
#     untreated_df: pd.DataFrame,
#     choose_field: str,
# ):
#     """
#     Creates a three-subplot plot comparing a specified metric vs. Day for
#     healthy, treated tumor, and untreated tumor tissue from Ben's cohort.

#     Args:
#         healthy_df (pd.DataFrame): DataFrame containing healthy tissue data.
#         treated_df (pd.DataFrame): DataFrame containing treated tumor data.
#         untreated_df (pd.DataFrame): DataFrame containing untreated tumor data.
#         choose_field (str): The column name of the metric being plotted.
#     """
#     # Create the figure with three subplots
#     fig, (ax_healthy, ax_treated, ax_untreated) = plt.subplots(
#         1, 3, figsize=(24, 8), sharey=True
#     )

#     # Combine unique animal IDs from all dataframes for a consistent color map
#     all_unique_animals = pd.concat(
#         [healthy_df["animal_id"], treated_df["animal_id"], untreated_df["animal_id"]]
#     ).unique()
#     colormap = plt.cm.get_cmap("tab20", len(all_unique_animals))
#     color_map = {
#         animal_id: colormap(i) for i, animal_id in enumerate(all_unique_animals)
#     }

#     # Plot Healthy Tissue Data
#     for animal_id in healthy_df["animal_id"].unique():
#         df_plot = healthy_df[healthy_df["animal_id"] == animal_id]
#         ax_healthy.plot(
#             df_plot["Day"],
#             df_plot["metric_value"],
#             marker="o",
#             linestyle="-",
#             color=color_map[animal_id],
#             label=f"Animal {animal_id}",
#         )

#     ax_healthy.set_title("AXR vs. Day for Healthy Tissue", fontsize=16)
#     ax_healthy.set_xlabel("Day", fontsize=12)
#     ax_healthy.set_ylabel(r"AXR ROI av. [s$^{-1}$]", fontsize=12)
#     ax_healthy.grid(True, linestyle="--", alpha=0.6)

#     # Plot Treated Tumor Data
#     for animal_id in treated_df["animal_id"].unique():
#         df_plot = treated_df[treated_df["animal_id"] == animal_id]
#         ax_treated.plot(
#             df_plot["Day"],
#             df_plot["metric_value"],
#             marker="o",
#             linestyle="-",
#             color=color_map[animal_id],
#             label=f"Animal {animal_id}",
#         )

#     ax_treated.set_title("AXR vs. Day for Treated Tumor", fontsize=16)
#     ax_treated.set_xlabel("Day", fontsize=12)
#     ax_treated.grid(True, linestyle="--", alpha=0.6)

#     # Plot Untreated Tumor Data
#     for animal_id in untreated_df["animal_id"].unique():
#         df_plot = untreated_df[untreated_df["animal_id"] == animal_id]
#         ax_untreated.plot(
#             df_plot["Day"],
#             df_plot["metric_value"],
#             marker="o",
#             linestyle="-",
#             color=color_map[animal_id],
#             label=f"Animal {animal_id}",
#         )

#     ax_untreated.set_title("AXR vs. Day for Untreated Tumor", fontsize=16)
#     ax_untreated.set_xlabel("Day", fontsize=12)
#     ax_untreated.grid(True, linestyle="--", alpha=0.6)

#     # Create a single legend for the entire figure
#     fig.legend(
#         title="Animal ID",
#         bbox_to_anchor=(1.05, 1),
#         loc="upper left",
#     )

#     fig.tight_layout(rect=[0, 0, 0.9, 1])
#     plt.show()


def plot_ben_data(
    axr_healthy_df: pd.DataFrame,
    axr_treated_df: pd.DataFrame,
    axr_untreated_df: pd.DataFrame,
    adc_healthy_df: pd.DataFrame,
    adc_treated_df: pd.DataFrame,
    adc_untreated_df: pd.DataFrame,
    axr_metric_name: str,
    adc_metric_name: str,
):
    """
    Creates a multi-subplot plot comparing AXR and ADC vs. Day for
    healthy, treated tumor, and untreated tumor tissue.

    Args:
        axr_healthy_df (pd.DataFrame): AXR data for healthy tissue.
        axr_treated_df (pd.DataFrame): AXR data for treated tumor.
        axr_untreated_df (pd.DataFrame): AXR data for untreated tumor.
        adc_healthy_df (pd.DataFrame): ADC data for healthy tissue.
        adc_treated_df (pd.DataFrame): ADC data for treated tumor.
        adc_untreated_df (pd.DataFrame): ADC data for untreated tumor.
        axr_metric_name (str): The column name of the AXR metric.
        adc_metric_name (str): The column name of the ADC metric.
    """
    fig, axes = plt.subplots(2, 3, figsize=(24, 12), sharey="row", sharex=False)

    # Combine unique animal IDs from all dataframes for a consistent color map
    all_unique_animals = pd.concat(
        [
            axr_healthy_df["animal_id"],
            axr_treated_df["animal_id"],
            axr_untreated_df["animal_id"],
        ]
    ).unique()
    colormap = plt.cm.get_cmap("tab20", len(all_unique_animals))
    color_map = {
        animal_id: colormap(i) for i, animal_id in enumerate(all_unique_animals)
    }

    def plot_subplot(ax, df, metric_name, title):
        for animal_id in df["animal_id"].unique():
            df_plot = df[df["animal_id"] == animal_id]
            ax.plot(
                df_plot["Day"],
                df_plot["metric_value"],
                marker="o",
                linestyle="-",
                color=color_map[animal_id],
                label=f"Animal {animal_id}",
            )
        ax.set_title(title, fontsize=16)
        ax.grid(True, linestyle="--", alpha=0.6)
        if ax.get_subplotspec().is_first_col():
            ax.set_ylabel(metric_name, fontsize=12)
        ax.set_xlabel("Day", fontsize=12)

    # Plot AXR data in the first row
    plot_subplot(axes[0, 0], axr_healthy_df, axr_metric_name, "AXR Healthy Tissue")
    plot_subplot(axes[0, 1], axr_treated_df, axr_metric_name, "AXR Treated Tumor")
    plot_subplot(axes[0, 2], axr_untreated_df, axr_metric_name, "AXR Untreated Tumor")

    # Plot ADC data in the second row
    plot_subplot(axes[1, 0], adc_healthy_df, adc_metric_name, "ADC Healthy Tissue")
    plot_subplot(axes[1, 1], adc_treated_df, adc_metric_name, "ADC Treated Tumor")
    plot_subplot(axes[1, 2], adc_untreated_df, adc_metric_name, "ADC Untreated Tumor")

    # Create a single legend for the entire figure using handles from one subplot
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        title="Animal ID",
        bbox_to_anchor=(1.0, 0.5),
        loc="center left",
    )

    fig.tight_layout()
    plt.show()


# --- New function for combined plots starts here ---
def plot_combined_cohorts(
    healthy_df_jacopo: pd.DataFrame,
    tumor_df_jacopo: pd.DataFrame,
    healthy_df_ben: pd.DataFrame,
    tumor_df_ben: pd.DataFrame,
    axr_field_jacopo: str,
    adc_field_jacopo: str,
    axr_field_ben: str,
    adc_field_ben: str,
):
    """
    Creates a 2x2 plot comparing AXR and ADC vs. Day for healthy and tumor tissue,
    combining data from both Jacopo's and Ben's cohorts.

    Args:
        healthy_df_jacopo (pd.DataFrame): Jacopo's healthy tissue data.
        tumor_df_jacopo (pd.DataFrame): Jacopo's tumor tissue data.
        healthy_df_ben (pd.DataFrame): Ben's healthy tissue data.
        treated_df_ben (pd.DataFrame): Ben's treated tumor tissue data.
        axr_field_jacopo (str): The column name for AXR in Jacopo's data.
        adc_field_jacopo (str): The column name for ADC in Jacopo's data.
        axr_field_ben (str): The column name for AXR in Ben's data.
        adc_field_ben (str): The column name for ADC in Ben's data.
    """
    fig, axes = plt.subplots(2, 2, figsize=(24, 12), sharex=True)
    alpha_ben = 0.4

    # Combine all unique animal IDs from both cohorts for a consistent color map
    all_unique_animals = pd.concat(
        [
            healthy_df_jacopo["animal_id"],
            tumor_df_jacopo["animal_id"],
            healthy_df_ben["animal_id"],
            tumor_df_ben["animal_id"],
        ]
    ).unique()
    colormap = plt.cm.get_cmap("tab20", len(all_unique_animals))
    color_map = {
        animal_id: colormap(i) for i, animal_id in enumerate(all_unique_animals)
    }

    # Define unit conversions and labels
    axr_y_label = r"AXR av. [s$^{-1}$] (x10$^{-3}$)"
    axr_y_multiplier = 1
    adc_y_label = r"ADC av. [10$^4$ mm$^2$ s$^{-1}$]"
    adc_y_multiplier = 1

    # --- Plot AXR data in the first row ---
    # Healthy AXR
    for animal_id in healthy_df_jacopo["animal_id"].unique():
        df_plot = healthy_df_jacopo[healthy_df_jacopo["animal_id"] == animal_id]
        best_slice_num = df_plot["best_slice"].iloc[0]
        axes[0, 0].plot(
            df_plot["Day"],
            df_plot[axr_field_jacopo] * axr_y_multiplier,
            marker="o",
            linestyle="-",
            color=color_map[animal_id],
            # label=f"J: {animal_id} (Slice {best_slice_num})",
        )
    for animal_id in healthy_df_ben["animal_id"].unique():
        df_plot = healthy_df_ben[healthy_df_ben["animal_id"] == animal_id]
        axes[0, 0].plot(
            df_plot["Day"],
            df_plot[axr_field_ben],
            marker="s",
            linestyle="--",
            color=color_map[animal_id],
            alpha=alpha_ben,
            # label=f"B: {animal_id}",
        )
    axes[0, 0].set_title("AXR Healthy Tissue", fontsize=16)
    axes[0, 0].set_ylabel(axr_y_label, fontsize=12)
    axes[0, 0].grid(True, linestyle="--", alpha=0.6)

    # Tumor AXR
    for animal_id in tumor_df_jacopo["animal_id"].unique():
        df_plot = tumor_df_jacopo[tumor_df_jacopo["animal_id"] == animal_id]
        best_slice_num = df_plot["best_slice"].iloc[0]
        axes[0, 1].plot(
            df_plot["Day"],
            df_plot[axr_field_jacopo] * axr_y_multiplier,
            marker="o",
            linestyle="-",
            color=color_map[animal_id],
            label=f"J: {animal_id} (Slice {best_slice_num})",
        )
    for animal_id in tumor_df_ben["animal_id"].unique():
        df_plot = tumor_df_ben[tumor_df_ben["animal_id"] == animal_id]
        axes[0, 1].plot(
            df_plot["Day"],
            df_plot[axr_field_ben],
            marker="s",
            linestyle="--",
            color=color_map[animal_id],
            alpha=alpha_ben,
            label=f"B: {animal_id}",
        )
    axes[0, 1].set_title("AXR Tumor Tissue", fontsize=16)
    axes[0, 1].grid(True, linestyle="--", alpha=0.6)

    # --- Plot ADC data in the second row ---
    # Healthy ADC
    for animal_id in healthy_df_jacopo["animal_id"].unique():
        df_plot = healthy_df_jacopo[healthy_df_jacopo["animal_id"] == animal_id]
        best_slice_num = df_plot["best_slice"].iloc[0]
        axes[1, 0].plot(
            df_plot["Day"],
            df_plot[adc_field_jacopo] * adc_y_multiplier,
            marker="o",
            linestyle="-",
            color=color_map[animal_id],
            # label=f"J: {animal_id} (Slice {best_slice_num})",
        )
    for animal_id in healthy_df_ben["animal_id"].unique():
        df_plot = healthy_df_ben[healthy_df_ben["animal_id"] == animal_id]
        axes[1, 0].plot(
            df_plot["Day"],
            df_plot[adc_field_ben],
            marker="s",
            linestyle="--",
            color=color_map[animal_id],
            alpha=alpha_ben,
            # label=f"B: {animal_id}",
        )
    axes[1, 0].set_title("ADC Healthy Tissue", fontsize=16)
    axes[1, 0].set_xlabel("Day", fontsize=12)
    axes[1, 0].set_ylabel(adc_y_label, fontsize=12)
    axes[1, 0].grid(True, linestyle="--", alpha=0.6)

    # Tumor ADC
    for animal_id in tumor_df_jacopo["animal_id"].unique():
        df_plot = tumor_df_jacopo[tumor_df_jacopo["animal_id"] == animal_id]
        best_slice_num = df_plot["best_slice"].iloc[0]
        axes[1, 1].plot(
            df_plot["Day"],
            df_plot[adc_field_jacopo] * adc_y_multiplier,
            marker="o",
            linestyle="-",
            color=color_map[animal_id],
            # label=f"J: {animal_id} (Slice {best_slice_num})",
        )
    for animal_id in tumor_df_ben["animal_id"].unique():
        df_plot = tumor_df_ben[tumor_df_ben["animal_id"] == animal_id]
        axes[1, 1].plot(
            df_plot["Day"],
            df_plot[adc_field_ben],
            marker="s",
            linestyle="--",
            color=color_map[animal_id],
            alpha=alpha_ben,
            # label=f"B: {animal_id}",
        )
    axes[1, 1].set_title("ADC Tumor Tissue", fontsize=16)
    axes[1, 1].set_xlabel("Day", fontsize=12)
    axes[1, 1].grid(True, linestyle="--", alpha=0.6)

    # Create a single legend for the entire figure
    axes[0, 1].legend(
        title="Animal ID & Cohort",
        bbox_to_anchor=(1.05, 1),
        loc="upper left",
    )
    axes[0, 0].set_ylim(0, 9)
    axes[0, 1].set_ylim(0, 9)
    axes[1, 0].set_ylim(4, 13)
    axes[1, 1].set_ylim(4, 13)

    fig.tight_layout(rect=[0, 0, 0.9, 1])
    plt.show()
