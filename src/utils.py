"""Utils for FEXI analysis."""

import pandas as pd
import numpy as np
from scipy import stats
import re
from typing import Dict, Any
from constants import SORT_OPTIONS_JACOPO
from sorting import (
    get_best_slice_data,
    get_slice_by_variability,
    get_slice_by_trend,
    get_slice_by_quality,
    get_fixed_slice_data,
)


def get_master_df_jacopo(sort_jacopo, all_dfs_jacopo, axr_to_process_jacopo):
    """Create master dataframe for Jacopo's cohorts based on sorting option."""
    if sort_jacopo not in SORT_OPTIONS_JACOPO:
        raise ValueError(f"Invalid sort option: {sort_jacopo}")
    elif sort_jacopo == "slice":
        master_df = get_fixed_slice_data(
            dataframes=all_dfs_jacopo,
            choose_slice=1,
        )
    elif sort_jacopo == "variability":
        master_df = get_slice_by_variability(
            dataframes=all_dfs_jacopo, metric_column=axr_to_process_jacopo
        )
    elif sort_jacopo == "best":
        master_df = get_best_slice_data(
            dataframes=all_dfs_jacopo, metric_column=axr_to_process_jacopo
        )
    elif sort_jacopo == "trend":
        master_df = get_slice_by_trend(
            dataframes=all_dfs_jacopo, metric_column=axr_to_process_jacopo
        )
    elif sort_jacopo == "quality":
        master_df = get_slice_by_quality(
            dataframes=all_dfs_jacopo, metric_column=axr_to_process_jacopo
        )
    else:
        raise ValueError(f"Unhandled sort option: {sort_jacopo}")
    return master_df


def print_stats_jacopo(axr_stats, adc_stats):
    """print stats for Jacopo's cohorts."""
    print("AXR Statistics (grouped by Day):")
    print(axr_stats)
    print("\nADC Statistics (grouped by Day):")
    print(adc_stats)


def extract_data(
    dataframes: dict, choose_slice: int = 0, metric_column: str = "AXR av. [s^1]"
):
    """
    Extracts data for a specific slice and metric across all animals.

    Args:
        dataframes: A dictionary of pandas DataFrames.
        choose_slice: The specific slice number to filter by.
        metric_column: The name of the column containing the metric to extract.

    Returns:
        pd.DataFrame: A DataFrame containing 'Day', the chosen metric, 'source', 'brain_region',
                      and 'animal_id' for the specified slice.
    """
    data_for_plotting = []

    for key, df in dataframes.items():
        if "Slice" in df.columns and metric_column in df.columns:
            df_slice = df[df["Slice"] == choose_slice].copy()

            if not df_slice.empty:
                # Add metadata from the key
                df_slice["source"] = key
                match = re.search(r"axr_(\d+)_(\w+)", key)
                if match:
                    animal_id = match.group(1)
                    region_code = match.group(2)
                    df_slice["animal_id"] = animal_id
                    df_slice["brain_region"] = (
                        "healthy" if region_code == "hlt" else "tumor"
                    )
                df_slice["best_slice"] = choose_slice
                data_for_plotting.append(
                    df_slice[
                        [
                            "Day",
                            metric_column,
                            "source",
                            "animal_id",
                            "brain_region",
                            "best_slice",
                        ]
                    ]
                )

    return pd.concat(data_for_plotting, ignore_index=True)


def inspect_dfs(dfs, key):
    """
    Inspects a specific DataFrame in the provided dictionary by printing its shape and head.

    Args:
        dfs (dict): A dictionary of pandas DataFrames.
        key (str): The key corresponding to the DataFrame to inspect.
    """
    try:
        df = dfs[key]
        print(f"Inspecting DataFrame: {key}")
        print("-" * 40)
        print(f"Shape: {df.shape}")
        print("\nHead of the DataFrame:")
        print(df.head())
    except KeyError:
        print(f"Error: The key '{key}' was not found in the loaded data.")
        print("Available keys are:", dfs.keys())


def filter_by_animal_group(df: pd.DataFrame, group_ids: list):
    """
    Filters a master DataFrame to return a new DataFrame containing only the data
    for the animals whose IDs are in the specified list.

    Args:
        df: The combined DataFrame containing data from all animals.
        group_ids: A list of animal IDs to filter by.

    Returns:
        pd.DataFrame: A new DataFrame containing only the data for the specified group.
    """
    return df[df["animal_id"].isin(group_ids)].copy()


def get_combined_group_statistics(master_df: pd.DataFrame, field_to_analyze: str):
    """
    Computes summary statistics and performs a day-by-day t-test between
    the 'Healthy' and 'Tumor' groups in a combined master DataFrame.

    This function expects a 'group_type' column to already exist in the DataFrame.

    Args:
        master_df (pd.DataFrame): The combined DataFrame containing data from both cohorts.
        field_to_analyze (str): The column name of the metric to analyze.

    Returns:
        pd.DataFrame: A summary DataFrame with means, standard deviations, and p-values
                      for each day.
    """
    if "group_type" not in master_df.columns:
        raise ValueError(
            "DataFrame must contain a 'group_type' column for statistical analysis."
        )

    # Group by Day and group_type to get the mean and std dev
    summary = (
        master_df.groupby(["Day", "group_type"])[field_to_analyze]
        .agg(["mean", "std", "count"])
        .reset_index()
    )

    # Prepare for t-test by pivoting the summary table
    summary_pivoted = summary.pivot_table(
        index="Day", columns="group_type", values=["mean", "std", "count"]
    )

    # Perform a t-test for each day
    p_values = {}
    for day in master_df["Day"].unique():
        healthy_data = master_df[
            (master_df["Day"] == day) & (master_df["group_type"] == "Healthy")
        ][field_to_analyze].dropna()
        tumor_data = master_df[
            (master_df["Day"] == day) & (master_df["group_type"] == "Tumor")
        ][field_to_analyze].dropna()

        # Check if there is enough data to perform a t-test
        if len(healthy_data) > 1 and len(tumor_data) > 1:
            # Use `ttest_ind` for independent samples t-test
            _, p_value = stats.ttest_ind(healthy_data, tumor_data, equal_var=False)
            p_values[day] = p_value
        else:
            p_values[day] = np.nan

    summary_pivoted["p_value"] = summary_pivoted.index.map(p_values)

    return summary_pivoted


def get_four_group_statistics(
    healthy_df_1: pd.DataFrame,
    healthy_df_2: pd.DataFrame,
    tumor_df_1: pd.DataFrame,
    tumor_df_2: pd.DataFrame,
    field_to_analyze: str,
):
    """
    Performs a day-by-day t-test between two combined healthy groups and two combined tumor groups.

    Args:
        healthy_df_1 (pd.DataFrame): The first DataFrame containing healthy data.
        healthy_df_2 (pd.DataFrame): The second DataFrame containing healthy data.
        tumor_df_1 (pd.DataFrame): The first DataFrame containing tumor data.
        tumor_df_2 (pd.DataFrame): The second DataFrame containing tumor data.
        field_to_analyze (str): The column name of the metric to analyze.

    Returns:
        pd.DataFrame: A summary DataFrame with means, standard deviations, and p-values
                      for each day, comparing the two combined groups.
    """
    all_healthy_df = pd.concat([healthy_df_1, healthy_df_2], ignore_index=True)
    all_tumor_df = pd.concat([tumor_df_1, tumor_df_2], ignore_index=True)

    all_healthy_df["group_type"] = "Healthy"
    all_tumor_df["group_type"] = "Tumor"

    master_df = pd.concat([all_healthy_df, all_tumor_df], ignore_index=True)

    return get_combined_group_statistics(
        master_df=master_df, field_to_analyze=field_to_analyze
    )
