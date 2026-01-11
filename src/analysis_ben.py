"""FEXI Analysis for Ben's cohorts."""

from loading import load_all_dfs_ben
from sorting import (
    extract_and_combine_data_ben,
)
from plotting import plot_axr_comparison, plot_ben_data
from utils import inspect_dfs


if __name__ == "__main__":
    dfs_ben = load_all_dfs_ben()
    df_to_inspect_key = "SCH1-00828_healthy.csv"
    # inspect_dfs(dfs_ben, df_to_inspect_key)

    CHOOSE_METRIC_AXR_BEN = "AXR ROI av. [s^1]"
    CHOOSE_METRIC_ADC_BEN = "ADC$_0$ av. [10^4 mm^2 s^-1]"

    axr_master_df_ben = extract_and_combine_data_ben(
        dfs=dfs_ben, metric_name=CHOOSE_METRIC_AXR_BEN
    )
    adc_master_df_ben = extract_and_combine_data_ben(
        dfs=dfs_ben, metric_name=CHOOSE_METRIC_ADC_BEN
    )
    # print(axr_master_df_ben)

    axr_healthy_df = axr_master_df_ben[axr_master_df_ben["treatment"] == "healthy"]
    axr_treated_df = axr_master_df_ben[
        axr_master_df_ben["treatment"].isin(["treated", "tumour_treated"])
    ]
    axr_untreated_df = axr_master_df_ben[
        axr_master_df_ben["treatment"].isin(["untreated", "tumour_untreated"])
    ]
    adc_healthy_df = adc_master_df_ben[adc_master_df_ben["treatment"] == "healthy"]
    adc_treated_df = adc_master_df_ben[
        adc_master_df_ben["treatment"].isin(["treated", "tumour_treated"])
    ]
    adc_untreated_df = adc_master_df_ben[
        adc_master_df_ben["treatment"].isin(["untreated", "tumour_untreated"])
    ]

    plot_ben_data(
        axr_healthy_df,
        axr_treated_df,
        axr_untreated_df,
        adc_healthy_df,
        adc_treated_df,
        adc_untreated_df,
        CHOOSE_METRIC_AXR_BEN,
        CHOOSE_METRIC_ADC_BEN,
    )
