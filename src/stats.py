import pandas as pd
import numpy as np
from scipy import stats


def get_group_statistics(master_df: pd.DataFrame, field_to_analyze: str):
    """
    Computes summary statistics and performs a day-by-day t-test between healthy and tumor groups.

    Args:
        master_df (pd.DataFrame): The combined DataFrame containing data from all animals.
        field_to_analyze (str): The column name of the metric to analyze (e.g., 'AXR av. [s^1]').

    Returns:
        pd.DataFrame: A summary DataFrame with means, standard deviations, and p-values
                      for each day.
    """
    # Group by Day and brain_region to get the mean and std dev
    summary = (
        master_df.groupby(["Day", "brain_region"])[field_to_analyze]
        .agg(["mean", "std", "count"])
        .reset_index()
    )

    # Prepare for t-test by pivoting the summary table
    summary_pivoted = summary.pivot_table(
        index="Day", columns="brain_region", values=["mean", "std", "count"]
    )

    # Perform a t-test for each day
    p_values = {}
    for day in master_df["Day"].unique():
        healthy_data = master_df[
            (master_df["Day"] == day) & (master_df["brain_region"] == "healthy")
        ][field_to_analyze].dropna()
        tumor_data = master_df[
            (master_df["Day"] == day) & (master_df["brain_region"] == "tumor")
        ][field_to_analyze].dropna()

        # Check if there is enough data to perform a t-test
        if len(healthy_data) > 1 and len(tumor_data) > 1:
            # Use `ttest_ind` for independent samples t-test
            _, p_value = stats.ttest_ind(healthy_data, tumor_data, equal_var=False)
            p_values[day] = p_value
        else:
            p_values[day] = np.nan

    # Add p-values to the summary DataFrame
    summary_pivoted["p_value"] = summary_pivoted.index.map(p_values)

    return summary_pivoted
