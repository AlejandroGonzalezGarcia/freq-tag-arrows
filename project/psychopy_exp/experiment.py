from psychopy import visual, event, core
from .trials import Trial
from .config import build_config
from .utilities import display_message, save_results, save_to_project, define_mon

def run_experiment(stop_event=None, 
                   marker_queue=None, 
                   decode_active=None, 
                   decision_queue=None,
                   psychopy_params=None,
                   participant_id=None, 
                   run_dir=None,
                   results_queue=None
                   ):
    
    print("Starting PsychoPy Experiment")

    #---- import experiment parameters
    if psychopy_params is None:
        print("Using native psychopy parameters")
        params = build_config()
        participant_id = params.participant.participant_id
    else:
        print("Importing psychopy parameters")
        params = psychopy_params

    print(f"Participant: {participant_id}")
    print(params.monitor.units)
    # ---- define monitor
    mon = define_mon(params.monitor.resolution)

    #---- create window
    if params.monitor.fullscr == True:
        win = visual.Window(
            fullscr=True,
            monitor=mon,
            units=params.monitor.units,
            color="grey",
            waitBlanking=True
        )
    else:
        win = visual.Window(
            size=params.monitor.window_size,
            monitor=mon,
            units=params.monitor.units,
            color="grey",
            waitBlanking=True
        )

    core.wait(0.5)

    #---- intro message
    intro_text = "Welcome!"
    display_message(win, intro_text)

    # create trial list
    trial_list = Trial.create_trials(
        num_trials=params.ssvep.num_trials, 
        trial_duration=params.ssvep.trial_duration,
        freqs=params.stimulus.stimuli_frequencies, 
        positions=params.stimulus.stimuli_position,
        refresh_hz=params.monitor.refresh_rate,
        waveform=params.ssvep.waveform,
        size=params.stimulus.stimuli_size,
        win=win
        )
    # (num_trials, trial_duration, freqs, positions, refresh_hz, waveform, size, win)
    # (num_trials, trial_duration, freqs, positions, refresh_hz, win):

    for trial in trial_list:
        trial.describe_trial()


    #---- run experiment
    results = Trial.run_all_trials(
        trial_list, 
        params.ssvep.min_trial_duration, 
        win, 
        marker_queue=marker_queue,
        decode_active=decode_active,
        decision_queue=decision_queue,
        results_queue=results_queue
        )

    #---- save results
    # if run_dir is not None:
    #     save_to_project(results, run_dir)
    # else:
    #     save_results(participant_id, results)

    #---- end message
    end_text = "Thank you for completing the experiment. Bye!"
    display_message(win, end_text)

    # print(results)

    win.close()
    core.quit()

def main():
    run_experiment()

if __name__ == "__main__":
    main()