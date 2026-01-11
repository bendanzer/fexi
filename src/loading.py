"""df loading functions"""

import os
from pathlib import Path
import pandas as pd
from constants import ANIMAL_IDS, BRAIN_REGIONS
import logging

logger = logging.getLogger(__name__)


def load_all_dfs_jacopo():
    """
    Loads all CSV files from the 'src/data' directory into a dictionary of pandas DataFrames.

    The files are organized by cohort and then by animal ID and brain region.
    The function constructs file paths dynamically and stores each DataFrame
    in a dictionary with a descriptive key.

    Returns:
        dict: A dictionary where keys are descriptive strings (e.g., 'cohort1_axr_00846_hlt')
              and values are the corresponding pandas DataFrames.
    """
    dfs = {}

    # Adjust the base path to correctly point to the data directory
    base_path = Path(__file__).parent / "data" / "dfs_jacopo"
    logger.debug(base_path)

    # Mapping of Animal IDs to Cohorts for easy look-up
    id_cohort_map = {
        "00846": 1,
        "00847": 1,
        "00849": 1,
        "00851": 2,
        "00852": 2,
        "00853": 2,
        "00854": 2,
        "00855": 2,
        "00856": 3,
        "00857": 3,
        "00859": 3,
        "00860": 3,
        "00862": 4,
        "00863": 4,
        "00865": 4,
        "00866": 4,
        "00867": 4,
    }

    for animal_id in ANIMAL_IDS:
        cohort = id_cohort_map.get(animal_id)
        if not cohort:
            continue

        for region in BRAIN_REGIONS:
            region_suffix = "hlt" if region == "healthy" else "tum"
            file_name = f"axr_{animal_id}_{region_suffix}.csv"
            file_path = base_path / f"Cohort{cohort}" / file_name
            if file_path.exists():
                key = f"cohort{cohort}_axr_{animal_id}_{region_suffix}"
                dfs[key] = pd.read_csv(file_path)
                logger.debug(f"Loaded {key}")
            else:
                logger.debug(f"File not found: {file_path}")

    return dfs


def load_all_dfs_ben():
    """
    Loads all CSV files from the 'dfs_ben' directory into a dictionary of pandas DataFrames.
    This version is for a flat directory structure.

    Each file name is used to create a descriptive key for the DataFrame.

    Returns:
        dict: A dictionary where keys are descriptive strings (e.g., 'SCH1-00828_healthy.csv')
              and values are the corresponding pandas DataFrames.
    """
    dfs = {}

    # The base path now points directly to the directory with the CSV files
    base_path = Path(__file__).parent / "data" / "dfs_ben"
    logger.debug(f"Attempting to load data from: {base_path}")

    # Use a glob to find all CSV files directly within the directory
    for file_path in base_path.glob("*.csv"):
        try:
            # The key is the file name without the path
            key = file_path.name
            dfs[key] = pd.read_csv(file_path)
            logger.debug(f"Loaded {key}")
        except Exception as e:
            logger.debug(f"Error loading {file_path.name}: {e}")

    return dfs
