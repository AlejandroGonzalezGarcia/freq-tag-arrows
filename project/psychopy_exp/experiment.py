from psychopy import visual, event, core
from .trials import Trial
from .parameters import build_config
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

    # print("getActualFrameRate:", win.getActualFrameRate(nIdentical=20, nMaxFrames=300))
    # print("getMsPerFrame:", win.getMsPerFrame(nFrames=240, showVisual=False))

    #---- intro message
    intro_text = "Welcome!"
    display_message(win, intro_text)

    # create trial list
    trial_list = Trial.create_trials(
        params.ssvep.num_trials, params.ssvep.trial_duration, params.stimulus.stimuli_shapes,
        params.stimulus.stimuli_size, params.stimulus.stimuli_frequencies, params.stimulus.stimuli_position,
        params.monitor.refresh_rate, win
        )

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
    if run_dir is not None:
        save_to_project(results, run_dir)
    else:
        save_results(participant_id, results)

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