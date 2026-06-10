import numpy as np
from .targets import Target
import random
from psychopy import visual, core, event
from .utilities import display_message, send_marker, decode_flag, send_result, create_fixation
from pylsl import local_clock
from itertools import permutations

class Trial:
    trial_list = []

    def __init__(self, target_list, refresh_rate, duration, cued_frequency, cued_position):
        self.targets = target_list
        self.refresh_rate = refresh_rate
        self.duration = duration
        self.cued_frequency = cued_frequency
        self.cued_position = cued_position
        self.cued_direction = None
        self.cued_target = None

        # get cued label
        for target in target_list:
            if target.is_cued:
                self.cued_direction = target.label
                self.cued_target = target

        self.target_chosen = None
        self.direction_chosen = None
        self.trial_correct = None
        self.fixation = None

        # calculate frames for trial
        self.total_frames = int(self.refresh_rate * self.duration)
    
    def run_trial(self, min_time, win, trial_num, marker_queue=None, decode_active=None, decision_queue=None, results_queue=None):

        # send marker for trial start (includes text)
        if marker_queue:
            # win.callOnFlip(send_marker, marker_queue, "trial start", trial_num)
            send_marker(marker_queue, "trial start", trial_num) # send marker as soon as trial starts

        # direct participant where to look
        direction_message = f"Look at the target on the {self.cued_direction} of the screen."
        display_message(win, direction_message)

        min_frames = int(self.refresh_rate * min_time) # no response possible before this frame is reached
        if decode_active:
            print(f"Will begin decoding after {min_time}s from stimulus onset")

        frameN = 0 # frame counter for iteration
        response = None # response
        rt = None # response time

        event.clearEvents() # clear events

        # fixation
        self.fixation = create_fixation(win, self.targets, self.cued_direction)
        self.fixation.draw()
        win.flip()
        core.wait(1.0)

        # start clock and reset it before stimulus onset
        clock = core.Clock()
        clock.reset()

        result = {}

        decision = None
        decision_time = None
        onset_marker = False
        decode_started = False
        while frameN < self.total_frames:
            # exit condition
            keys = event.getKeys(
                keyList=['escape', 'q']
            )

            # draw fixation
            self.fixation.draw()

            # draw target 
            for target in self.targets:
                # print(f"Drawing {target.shape}")
                target.draw_target(frameN)
            # send marker for stimulus onset
            if not onset_marker and marker_queue:
                win.callOnFlip(
                    send_marker, 
                    marker_queue, "stimulus onset", trial_num
                    )
                onset_marker = True # make sure code above is only executed upon stimulus onset
                print(f"Stimulus onset at roughly {clock.getTime()}s into trial.")
            
            # open decoding only once response window is allowed
            if frameN == min_frames and not decode_started and decode_active is not None:
                win.callOnFlip(
                    decode_flag,
                    decode_active, "start"
                    )
                if marker_queue:
                    win.callOnFlip(
                        send_marker,
                        marker_queue, "decode start", trial_num
                    )
                print(f"Started decoding at roughly {clock.getTime()}s into trial.")
                decode_started = True
            
            if decode_started:
                # declare decision message
                if decision_queue is not None:
                    try:
                        decision = decision_queue.get_nowait() # receives selected frequency from decoding algorithm
                        print(f"Received decision: {decision['decision']} Hz")
                        decision_time = clock.getTime()
                    except:   
                        decision = None
            
            # update window
            win.flip()

            # escape condition
            for key in keys:
                if key == 'escape' or key == 'q':
                    win.close()
                    core.quit()
            
            # end trial if response is recorded
            if decision is not None:
                break
            
            # increment frame counter
            frameN += 1

        # stop decoding
        if decode_active is not None:
                decode_flag(decode_active, "stop")
        # send marker for end of trial
        if marker_queue:
            if decode_active is not None:
                send_marker(marker_queue,"decode end", trial_num)
            send_marker(marker_queue, "trial end", trial_num)

        # map decision to location and determine whether correct or not
        if decision is not None:
            for target in self.targets:
                if target.freq == decision['decision']: # flickering frequency equals frequency selected by algorithm
                    # assign chosen target based on frequency
                    print(f"Target selected: {target.shape} at position: {target.position} ({target.label}) flickering at: {target.freq} Hz")
                    self.target_chosen = target
                    if self.target_chosen.position[0] > 0: # case where x coordinates of chosen are on the right half of screen
                        self.direction_chosen = "right"
                    else: # case where x coordinates of chosen target are on left hand of the screen
                        self.direction_chosen = "left"
                # if target direction is equal to direction told to look at in the trial
                if target.direction == self.direction:
                    self.cued_target = target
                    print(f"Target to look at: {target.shape} at position: {target.position} ({target.label}) flickering at: {target.freq} Hz")

        self.trial_correct = True if self.cued_direction == self.direction_chosen else False

        print(f"Trial correct: {self.trial_correct}")

        print(f"Trial duration: {clock.getTime()}")
        print(f"Number of frames in trial: {frameN}")

        result_to_send = {}
        result_to_send["trial"] = trial_num
        result_to_send["target_direction"] = self.cued_direction
        result_to_send["target_frequency"] = self.cued_target.freq
        if results_queue is not None:
            result_to_send["response_frequency"] = self.target_chosen.freq
            result_to_send["rt"] = decision_time
            result_to_send["correct"] = self.trial_correct
            result_to_send["response"] = self.direction_chosen
            send_result(results_queue, result_to_send)

        # print(f"trial results: {result}")

        display_message(win, f"Your decision: {self.direction_chosen}\nTold to look at: {self.cued_direction}")
        win.flip()

        return result 


    @staticmethod
    def create_trials(num_trials, trial_duration, freqs, positions, refresh_hz, waveform, size, win):
        """
        generate counterbalanced SSVEP trials

        parameters
        ----
        num_trials: int
            number of trials to create per permutation
        
        freqs: list
            frequencies to assign to positions
            ex: [10, 15]
        
        positions: list
            target positions
        
        returns
        -----
        trials: list of trial objects
        """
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
        
        final_trial_list = []
        for i, trial in enumerate(trials):
            target_list = []
            for target in trial['targets']:
                target_list.append(Target(
                    freq=target['frequency'],
                    is_cued=target['is_cued'],
                    win=win,
                    waveform=waveform,
                    refresh_hz=refresh_hz,
                    size=size,
                    position=target['position']
                ))
            final_trial_list.append(Trial(
                target_list=target_list,
                refresh_rate=refresh_hz,
                duration=trial_duration,
                cued_frequency=trial['cued_frequency'],
                cued_position=trial['cued_position']
            ))
        random.shuffle(final_trial_list)
        return final_trial_list
    
    @staticmethod
    def run_all_trials(trial_list, min_trial_duration, win, marker_queue=None, decode_active=None, trial_pause=3.0, decision_queue=None, results_queue=None):
        """
        iterates over list of trials and displays them

        params
        ----
        trial_list: List[Trial]
            list of trials to display
        min_trial_duration: int
            minimum duration of trial before a response is allowed
        win: visual.Window:
            psychopy window
        trial_pause: float
            time between trials
        """
        # initialize results dictionary
        trial_results = {}

        # -----main trial loop
        for i, trial in enumerate(trial_list):
            trial_num = i + 1
            # trial intro
            print(f"==== Starting trial {trial_num} ====\n")
            trial.describe_trial()

            # run trial and save it to results dictionary
            trial_results[f"Trial {trial_num}"] = trial.run_trial(min_trial_duration, win, trial_num, marker_queue, decode_active, decision_queue, results_queue)

            # end of trial
            print(f"\n==== End of trial {trial_num} ====")

            core.wait(trial_pause)

            if i < len(trial_list)-1:
                print("")
        return trial_results

        

    def describe_trial(self):
        description = f"Trial duration: {self.duration}\n\
cued frequency: {self.cued_frequency}\n\
cued position: {self.cued_position}\n\
cued direction: {self.cued_direction}\n"
        for i, target in enumerate(self.targets):
            description += f"target {i+1}\nfrequency: {target.freq}\n\
position: {target.position}\nframes per cycle: {target.frames_per_cycle}\n\
arrow direction: {target.label}"
            if i < len(self.targets)-1:
                description += "\n"
        description += "\n"

        print(description)



