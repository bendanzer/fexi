"""FEXI Analysis for Jacopo's cohorts."""

# %%
from utils import (
    filter_by_animal_group,
    get_master_df_jacopo,
    get_four_group_statistics,
)
from loading import load_all_dfs_jacopo, load_all_dfs_ben
from sorting import (
    extract_and_combine_data_ben_new,
)
from stats import get_group_statistics
from plotting import plot_combined_cohorts
from constants import (
    CHOOSE_FIELD_AXR_ROI_AV,
    CHOOSE_FIELD_AXR_ROI_STD,
    CHOOSE_FIELD_AXR,
    CHOOSE_FIELD_AXR_STD,
    CHOOSE_FIELD_ADC,
    ANIMAL_IDS_BB,
    ANIMAL_IDS_MB,
    ANIMAL_IDS_CTRL,
    CHOOSE_METRIC_AXR_BEN,
    CHOOSE_METRIC_ADC_BEN,
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# %%
# pylint: disable=invalid-name
if __name__ == "__main__":
    all_dfs_jacopo = load_all_dfs_jacopo()
    all_dfs_ben = load_all_dfs_ben()

    # config params.
    sort_jacopo = "slice"
    group_to_process_jacopo = ANIMAL_IDS_MB + ANIMAL_IDS_BB

    # probably dont change, could if you wanted.
    axr_to_process_jacopo = CHOOSE_FIELD_AXR_ROI_AV
    std_to_process_jacopo = CHOOSE_FIELD_AXR_ROI_STD
    adc_to_process_jacopo = CHOOSE_FIELD_ADC

    master_df_jacopo = get_master_df_jacopo(
        sort_jacopo, all_dfs_jacopo, axr_to_process_jacopo
    )
    master_df_jacopo = filter_by_animal_group(
        df=master_df_jacopo, group_ids=group_to_process_jacopo
    )

    healthy_df_jacopo = master_df_jacopo[master_df_jacopo["brain_region"] == "healthy"]
    tumor_df_jacopo = master_df_jacopo[master_df_jacopo["brain_region"] == "tumor"]

    axr_stats = get_group_statistics(
        master_df=master_df_jacopo, field_to_analyze=axr_to_process_jacopo
    )
    adc_stats = get_group_statistics(
        master_df=master_df_jacopo, field_to_analyze=adc_to_process_jacopo
    )
    # print_stats_jacopo(axr_stats, adc_stats)

    ###

    master_df_ben = extract_and_combine_data_ben_new(all_dfs_ben)
    healthy_df_ben = master_df_ben[master_df_ben["region"] == "healthy"]
    tumor_df_ben = master_df_ben[master_df_ben["region"] == "treated"]

    ###

    stats_combined = get_four_group_statistics(
        healthy_df_1=healthy_df_jacopo,
        tumor_df_1=tumor_df_jacopo,
        healthy_df_2=healthy_df_ben,
        tumor_df_2=tumor_df_ben,
        field_to_analyze=axr_to_process_jacopo,
    )
    logger.info("Combined AXR Statistics: \n%s", stats_combined)

    plot_combined_cohorts(
        healthy_df_jacopo=healthy_df_jacopo,
        tumor_df_jacopo=tumor_df_jacopo,
        healthy_df_ben=healthy_df_ben,
        tumor_df_ben=tumor_df_ben,
        axr_field_jacopo=axr_to_process_jacopo,
        adc_field_jacopo=adc_to_process_jacopo,
        axr_field_ben=CHOOSE_METRIC_AXR_BEN,
        adc_field_ben=CHOOSE_METRIC_ADC_BEN,
    )

# %%
