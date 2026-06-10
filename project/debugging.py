import numpy as np
from itertools import permutations

def create_trials(num_trials, freqs, positions, refresh_hz):
    if len(freqs) != len(positions):
            raise ValueError("freqs and positions must have the same length")

    # initialize trial list
    if len(freqs) != len(positions):
        raise ValueError("freqs and positions must have the same length.")

    trials = []

    n_targets = len(positions)

    for freq_perm in permutations(freqs):
        for cued_index in range(n_targets):
            for _ in range(num_trials):

                targets = []

                for i in range(n_targets):
                    target = {
                        "position": positions[i],
                        "frequency": freq_perm[i],
                        "is_cued": i == cued_index,
                    }

                    targets.append(target)

                trial = {
                    "targets": targets,
                    "cued_index": cued_index,
                    "cued_position": positions[cued_index],
                    "cued_frequency": freq_perm[cued_index],
                }

                trials.append(trial)

    # print(trials)
    final_trial_list = []

    for i, trial in enumerate(trials):
        print(f"---Trial {i+1}---")
        target_list = []
        for target in trial['targets']:
            print(target)

                       

