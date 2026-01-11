"""FEXI Analysis for Jacopo's cohorts."""

# %%
from utils import filter_by_animal_group, get_master_df_jacopo, print_stats_jacopo
from loading import load_all_dfs_jacopo, load_all_dfs_ben
from sorting import (
    get_best_slice_data,
    get_slice_by_variability,
    get_slice_by_trend,
    get_slice_by_quality,
    get_fixed_slice_data,
)
from stats import get_group_statistics
from plotting import plot_axr_comparison
from constants import (
    CHOOSE_FIELD_AXR_ROI_AV,
    CHOOSE_FIELD_AXR_ROI_STD,
    CHOOSE_FIELD_AXR,
    CHOOSE_FIELD_AXR_STD,
    CHOOSE_FIELD_ADC,
    ANIMAL_IDS,
    ANIMAL_IDS_BB,
    ANIMAL_IDS_MB,
    ANIMAL_IDS_CTRL,
)

# %%
# pylint: disable=invalid-name
if __name__ == "__main__":
    all_dfs_jacopo = load_all_dfs_jacopo()

    axr_to_process = CHOOSE_FIELD_AXR_ROI_AV
    std_to_process = CHOOSE_FIELD_AXR_ROI_STD
    adc_to_process = CHOOSE_FIELD_ADC
    group_to_process = ANIMAL_IDS_CTRL  # + ANIMAL_IDS_BB

    # master_df = extract_data(
    #     dataframes=all_dfs_jacopo, choose_slice=2, metric_column=axr_to_process
    # )
    # master_df = get_slice_by_variability(
    #     dataframes=all_dfs_jacopo, metric_column=axr_to_process
    # )
    # master_df = get_best_slice_data(
    #     dataframes=all_dfs_jacopo, metric_column=axr_to_process
    # )
    # master_df = get_slice_by_trend(
    #     dataframes=all_dfs_jacopo, metric_column=axr_to_process
    # )
    # master_df = get_slice_by_quality(
    #     dataframes=all_dfs_jacopo, metric_column=axr_to_process
    # )

    master_df = get_fixed_slice_data(
        dataframes=all_dfs_jacopo,
        choose_slice=1,
    )

    master_df = filter_by_animal_group(df=master_df, group_ids=group_to_process)
    # print(master_df.head())

    healthy_df = master_df[master_df["brain_region"] == "healthy"]
    tumor_df = master_df[master_df["brain_region"] == "tumor"]

    axr_stats = get_group_statistics(
        master_df=master_df, field_to_analyze=axr_to_process
    )
    adc_stats = get_group_statistics(
        master_df=master_df, field_to_analyze=adc_to_process
    )
    print_stats_jacopo(axr_stats, adc_stats)

    plot_axr_comparison(
        healthy_df,
        tumor_df,
        axr_field=axr_to_process,
        adc_field=adc_to_process,
        ymax=12,
        axr_y_multiplier=1,
        # ids=group_to_process,
    )

# %%
