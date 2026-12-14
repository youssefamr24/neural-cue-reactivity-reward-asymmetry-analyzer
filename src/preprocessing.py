"""
Data loading, MNE formatting, 10-20 montage assignment, and spatial filtering
(Common Average Reference) for the DEAP EEG dataset.
"""

import pickle
from pathlib import Path
import numpy as np
import pandas as pd
import mne

from src.config import (
    DATA_DIR,
    SFREQ,
    N_EEG_CHANNELS,
    BASELINE_SEC,
    DEAP_EEG_CHANNELS,
    RATING_THRESHOLD,
)


def load_deap_subject(subject_id: int, data_dir: Path = DATA_DIR) -> tuple[np.ndarray, pd.DataFrame]:
    """
    Load preprocessed EEG data and behavioral ratings for a single DEAP subject.
    """
    file_path = data_dir / f"s{subject_id:02d}.dat"
    if not file_path.exists():
        raise FileNotFoundError(f"DEAP file not found at: {file_path}")

    with open(file_path, "rb") as f:
        raw_dict = pickle.load(f, encoding="latin1")

    # Keep only the first 32 EEG channels (exclude peripheral EOG/EMG/GSR channels 32-39)
    eeg_data = raw_dict["data"][:, :N_EEG_CHANNELS, :]

    labels_df = pd.DataFrame(
        raw_dict["labels"],
        columns=["valence", "arousal", "dominance", "liking"]
    )
    labels_df["trial"] = np.arange(1, len(labels_df) + 1)

    # Fixed-threshold binary labels (SAM scale > 5.0)
    labels_df["high_arousal"] = (labels_df["arousal"] > RATING_THRESHOLD).astype(int)
    labels_df["high_valence"] = (labels_df["valence"] > RATING_THRESHOLD).astype(int)

    return eeg_data, labels_df


def create_mne_epochs(
    eeg_data: np.ndarray,
    labels_df: pd.DataFrame,
    target_col: str = "high_arousal",
    apply_car: bool = True
) -> mne.EpochsArray:
    """
    Convert DEAP NumPy EEG array into an MNE EpochsArray with 10-20 montage
    and idempotent Common Average Reference (CAR) spatial filtering.
    """
    # Scale uV -> V for MNE internal consistency
    eeg_volts = eeg_data * 1e-6

    info = mne.create_info(
        ch_names=DEAP_EEG_CHANNELS,
        sfreq=SFREQ,
        ch_types="eeg"
    )

    # Assign Colin27 10-20 electrode coordinates for topographic plotting
    montage = mne.channels.make_standard_montage("colin27_1020")
    info.set_montage(montage)

    # Create MNE events aligned with stimulus onset (t = 0.0s after 3.0s baseline)
    n_trials = eeg_volts.shape[0]
    events = np.column_stack([
        np.arange(n_trials),
        np.zeros(n_trials, dtype=int),
        labels_df[target_col].values + 1  # Event IDs: 1 = Low, 2 = High
    ])
    event_id = {"low": 1, "high": 2}

    epochs = mne.EpochsArray(
        data=eeg_volts,
        info=info,
        events=events,
        event_id=event_id,
        tmin=-BASELINE_SEC,
        metadata=labels_df,
        verbose=False
    )

    # Idempotent safeguard: DEAP preprocessed data is already pre-CAR
    if apply_car:
        epochs.set_eeg_reference(ref_channels="average", projection=False, verbose=False)

    return epochs