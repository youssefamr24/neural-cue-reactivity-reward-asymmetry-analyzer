"""
Configuration constants and channel mappings for the DEAP dataset
and Neural Cue-Reactivity & Reward Asymmetry Analyzer.
"""

from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
RESULTS_DIR = PROJECT_ROOT / "results" / "figures"

# DEAP Dataset specifications (Koelstra et al., 2012)
SFREQ = 128.0  # Sampling frequency in Hz
N_SUBJECTS = 32
N_TRIALS = 40
N_EEG_CHANNELS = 32
BASELINE_SEC = 3.0
TRIAL_SEC = 60.0
TOTAL_SEC = 63.0

# Standard 10-20 EEG channel order for the first 32 channels in DEAP .dat files
DEAP_EEG_CHANNELS = [
    "Fp1", "AF3", "F3", "F7", "FC5", "FC1", "C3", "T7",
    "CP5", "CP1", "P3", "P7", "PO3", "O1", "Oz", "Pz",
    "Fp2", "AF4", "Fz", "F4", "F8", "FC6", "FC2", "Cz",
    "C4", "T8", "CP6", "CP2", "P4", "P8", "PO4", "O2"
]

# Regions of Interest (ROIs) mapped to target neural signatures
ROI_CHANNELS = {
    "left_frontal": ["F3"],                   # Approach motivation (FAA)
    "right_frontal": ["F4"],                  # Withdrawal motivation (FAA)
    "frontal_midline": ["Fz", "FC1", "FC2"],  # Cognitive control (Theta)
    "centro_parietal": ["Pz", "CP1", "CP2"]   # Cue-reactivity (P300 / LPP)
}

# Canonical EEG frequency bands (Hz)
FREQ_BANDS = {
    "theta": (4.0, 7.0),
    "alpha": (8.0, 12.0),
    "beta": (13.0, 30.0)
}

# Rating threshold for binary state labeling (1-9 SAM scale)
RATING_THRESHOLD = 5.0