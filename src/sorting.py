"""This module contains functions to sort the data in various ways."""

import re
import pandas as pd
import numpy as np


def get_best_slice_data(dataframes: dict, metric_column: str = "AXR av. [s^1]"):
    """
    Identifies the most representative slice for each animal based on the metric
    and tissue type, then extracts and combines the data.

    - For tumor tissue, selects the slice with the highest average metric value.
    - For healthy tissue, selects the slice with the lowest average metric value.

    Args:
        dataframes (dict): A dictionary of pandas DataFrames.
        metric_column (str): The column name of the metric to analyze.

    Returns:
        pd.DataFrame: A single DataFrame containing the aligned 'best' slice data for all animals.
    """
    best_slice_data = []

    for key, df in dataframes.items():
        if "Slice" in df.columns and metric_column in df.columns:
            match = re.search(r"axr_(\d+)_(\w+)", key)
            if not match:
                continue

            animal_id = match.group(1)
            region_code = match.group(2)
            brain_region = "healthy" if region_code == "hlt" else "tumor"

            grouped_by_slice = df.groupby("Slice")[metric_column].mean()
            if brain_region == "healthy":
                best_slice = grouped_by_slice.idxmin()
            else:
                best_slice = grouped_by_slice.idxmax()

            df_best_slice = df[df["Slice"] == best_slice].copy()

            df_best_slice["animal_id"] = animal_id
            df_best_slice["brain_region"] = brain_region
            df_best_slice["best_slice"] = best_slice

            best_slice_data.append(df_best_slice)

    return pd.concat(best_slice_data, ignore_index=True)


def get_slice_by_variability(dataframes: dict, metric_column: str = "AXR av. [s^1]"):
    """
    Identify most representative slice for each animal based on the metric's
    variability (standard deviation) over time (in a slice), extract, and combine the data.

    - tumor tissue   -> select slice with highest standard deviation.
    - healthy tissue -> select slice with lowest standard deviation.

    Args:
        dataframes: A dictionary of pandas DataFrames.
        metric_column: The column name of the metric to analyze.

    Returns:
        pd.DataFrame: A single DataFrame containing the aligned 'best' slice data for all animals.
    """
    best_slice_data = []

    for key, df in dataframes.items():
        if "Slice" in df.columns and metric_column in df.columns:
            match = re.search(r"axr_(\d+)_(\w+)", key)
            if not match:
                continue

            animal_id = match.group(1)
            region_code = match.group(2)
            brain_region = "healthy" if region_code == "hlt" else "tumor"

            grouped_by_slice = df.groupby("Slice")[metric_column].std()

            # Apply the new heuristic based on variability
            if brain_region == "healthy":
                best_slice = (
                    grouped_by_slice.idxmin()
                )  # Select slice with lowest std dev
            else:
                best_slice = (
                    grouped_by_slice.idxmax()
                )  # Select slice with highest std dev

            # Extract data for the single best slice
            df_best_slice = df[df["Slice"] == best_slice].copy()

            # Add metadata to the dataframe
            df_best_slice["animal_id"] = animal_id
            df_best_slice["brain_region"] = brain_region
            df_best_slice["best_slice"] = best_slice

            # Add to our list
            best_slice_data.append(df_best_slice)

    # Concatenate all data from the "best" slices into a single DataFrame
    return pd.concat(best_slice_data, ignore_index=True)


def get_slice_by_trend(dataframes: dict, metric_column: str = "AXR av. [s^1]"):
    """
    Identify most representative slice for each animal based on linear
    slope of the metric over time, extract, and combine the data.

    - tumor tissue   -> select slice with highest slope.
    - healthy tissue -> select slice with lowest slope.

    Args:
        dataframes: A dictionary of pandas DataFrames.
        metric_column: The column name of the metric to analyze.

    Returns:
        pd.DataFrame: A single DataFrame containing the aligned 'best' slice data for all animals.
    """
    best_slice_data = []

    for key, df in dataframes.items():
        if "Slice" in df.columns and metric_column in df.columns:
            match = re.search(r"axr_(\d+)_(\w+)", key)
            if not match:
                continue

            animal_id = match.group(1)
            region_code = match.group(2)
            brain_region = "healthy" if region_code == "hlt" else "tumor"

            slopes = {}
            for slice_num, slice_group in df.groupby("Slice"):
                if len(slice_group) > 1:  # Ensure there is enough data to fit a line
                    slope, _ = np.polyfit(
                        slice_group["Day"], slice_group[metric_column], 1
                    )
                    slopes[slice_num] = abs(slope)
                else:
                    slopes[slice_num] = 0  # No trend if only one data point

            if brain_region == "healthy":
                best_slice = min(slopes, key=slopes.get)
            else:  # "tumor"
                best_slice = max(slopes, key=slopes.get)

            df_best_slice = df[df["Slice"] == best_slice].copy()

            df_best_slice["animal_id"] = animal_id
            df_best_slice["brain_region"] = brain_region
            df_best_slice["best_slice"] = best_slice

            best_slice_data.append(df_best_slice)

    return pd.concat(best_slice_data, ignore_index=True)


def categorize_dfs_ben(dfs: dict) -> dict:
    """
    Categorizes a dictionary of pandas DataFrames from the dfs_ben cohort
    into separate lists for healthy, treated tumor, and untreated tumor.

    Args:
        dfs (dict): A dictionary of DataFrames with keys based on filenames.

    Returns:
        dict: A dictionary with 'healthy', 'treated_tumor', and 'untreated_tumor'
              keys, where each value is a list of the corresponding DataFrames.
    """
    categorized_dfs = {"healthy": [], "treated_tumor": [], "untreated_tumor": []}

    for key, df in dfs.items():
        if "healthy" in key:
            categorized_dfs["healthy"].append(df)
        elif "treated" in key:
            categorized_dfs["treated_tumor"].append(df)
        elif "untreated" in key:
            categorized_dfs["untreated_tumor"].append(df)

    return categorized_dfs


def extract_and_combine_data_ben(dfs: dict, metric_name: str) -> pd.DataFrame:
    """
    Extracts a specific metric from a dictionary of wide-format DataFrames
    and combines them into a single long-format DataFrame for plotting.

    Args:
        dfs (dict): A dictionary of pandas DataFrames from the Ben cohort.
        metric_name (str): The name of the metric to extract (e.g., 'AXR ROI av. [s^1]').

    Returns:
        pd.DataFrame: A single long-format DataFrame with 'Day', the metric's value,
                      'animal_id', and 'treatment' columns.
    """
    combined_data = []

    for key, df in dfs.items():
        # Find the row corresponding to the chosen metric
        metric_row = df[df["Unnamed: 0"] == metric_name]

        if not metric_row.empty:
            # Transpose the row to make days into a column
            df_long = metric_row.drop(columns="Unnamed: 0").T.reset_index()
            df_long.columns = ["Day", "metric_value"]

            # Extract metadata from the filename
            match = re.search(r"SCH1-(\d+)_(\w+).csv", key)
            if match:
                animal_id = match.group(1)
                treatment = match.group(2)
                df_long["animal_id"] = animal_id
                df_long["treatment"] = treatment

            # Clean up the 'Day' column
            df_long["Day"] = df_long["Day"].str.replace("Day ", "").astype(int)

            combined_data.append(df_long)

    return pd.concat(combined_data, ignore_index=True)


def get_slice_by_quality(dataframes: dict, metric_column: str = "AXR std. [s^1]"):
    """
    Identifies the best quality slice for each animal based on the lowest average
    of the specified metric, and extracts and combines the data.

    This function selects the slice with the lowest mean of the specified metric
    (e.g., AXR standard deviation) for both tumor and healthy tissue.

    Args:
        dataframes (dict): A dictionary of pandas DataFrames.
        metric_column (str): The column name of the metric to analyze.

    Returns:
        pd.DataFrame: A single DataFrame containing the aligned 'best' slice data for all animals.
    """
    best_slice_data = []

    for key, df in dataframes.items():
        if "Slice" in df.columns and metric_column in df.columns:
            match = re.search(r"axr_(\d+)_(\w+)", key)
            if not match:
                continue

            animal_id = match.group(1)
            region_code = match.group(2)
            brain_region = "healthy" if region_code == "hlt" else "tumor"

            grouped_by_slice = df.groupby("Slice")[metric_column].mean()

            best_slice = grouped_by_slice.idxmin()

            df_best_slice = df[df["Slice"] == best_slice].copy()

            df_best_slice["animal_id"] = animal_id
            df_best_slice["brain_region"] = brain_region
            df_best_slice["best_slice"] = best_slice

            best_slice_data.append(df_best_slice)

    return pd.concat(best_slice_data, ignore_index=True)


def get_fixed_slice_data(dataframes: dict, choose_slice: int = 0):
    """
    Extracts data for a specified slice across all animals without sorting.

    Args:
        dataframes (dict): A dictionary of pandas DataFrames.
        choose_slice (int): The specific slice number to filter by.

    Returns:
        pd.DataFrame: A single DataFrame containing the data from the chosen slice.
    """
    master_df = []

    for key, df in dataframes.items():
        if "Slice" in df.columns and df["Slice"].isin([choose_slice]).any():
            df_slice = df[df["Slice"] == choose_slice].copy()

            # Extract metadata from the key
            match = re.search(r"axr_(\d+)_(\w+)", key)
            if match:
                animal_id = match.group(1)
                region_code = match.group(2)
                df_slice["animal_id"] = animal_id
                df_slice["brain_region"] = (
                    "healthy" if region_code == "hlt" else "tumor"
                )
                df_slice["best_slice"] = choose_slice

            master_df.append(df_slice)

    return pd.concat(master_df, ignore_index=True)


# def get_fixed_slice_data(dataframes: dict, choose_slice: int = 0, metric_column: str = "AXR av. [s^1]"):
#     """
#     Extracts data for a specified slice across all animals without sorting.

#     Args:
#         dataframes: A dictionary of pandas DataFrames.
#         choose_slice: The specific slice number to filter by.
#         metric_column: The name of the metric column to keep. This argument
#                              is included for consistency with other sorting functions,
#                              even though the function returns all columns.

#     Returns:
#         pd.DataFrame: A single DataFrame containing the data from the chosen slice.
#     """
#     master_df = []

#     for key, df in dataframes.items():
#         if "Slice" in df.columns and df["Slice"].isin([choose_slice]).any():
#             df_slice = df[df["Slice"] == choose_slice].copy()

#             # Extract metadata from the key
#             match = re.search(r"axr_(\d+)_(\w+)", key)
#             if match:
#                 animal_id = match.group(1)
#                 region_code = match.group(2)
#                 df_slice["animal_id"] = animal_id
#                 df_slice["brain_region"] = (
#                     "healthy" if region_code == "hlt" else "tumor"
#                 )
#                 df_slice["best_slice"] = choose_slice

#             master_df.append(df_slice)

#     return pd.concat(master_df, ignore_index=True)


def extract_and_combine_data_ben_new(dfs: dict) -> pd.DataFrame:
    """
    Transforms a dictionary of raw dataframes from Ben's cohort into a single,
    long-format master dataframe that is consistent with Jacopo's data.

    The function transposes the data, renames columns, and adds metadata
    such as 'animal_id' and 'region' (healthy, treated, untreated).

    Args:
        dfs (dict): A dictionary of pandas DataFrames from the Ben cohort.

    Returns:
        pd.DataFrame: A single long-format DataFrame with consistent columns
                      for all metrics.
    """
    combined_data = []

    for key, df in dfs.items():
        # Check if the file contains the expected structure
        if "Unnamed: 0" not in df.columns:
            continue

        # Transpose the DataFrame to make metrics into columns and Days into rows
        df_transposed = df.set_index("Unnamed: 0").T.reset_index()
        df_transposed = df_transposed.rename(columns={"index": "Day"})

        # Extract metadata from the filename
        match = re.search(r"SCH1-(\d+)_(\w+).csv", key)
        if not match:
            continue

        animal_id = match.group(1)
        # Extract the granular treatment type from the filename
        treatment_type = match.group(2)

        # Map the treatment type to the requested region names
        if treatment_type == "tumour_treated":
            region = "treated"
        elif treatment_type == "tumour_untreated":
            region = "untreated"
        else:
            region = treatment_type

        best_slice = 0  # All of Ben's data is already from a single slice

        # Add metadata columns, including both general brain region and specific treatment
        df_transposed["animal_id"] = animal_id
        df_transposed["region"] = region
        df_transposed["best_slice"] = best_slice

        # Clean up the 'Day' column to be a numeric value
        df_transposed["Day"] = df_transposed["Day"].str.replace("Day ", "").astype(int)

        # Append the processed DataFrame to our list
        combined_data.append(df_transposed)

    return pd.concat(combined_data, ignore_index=True)
