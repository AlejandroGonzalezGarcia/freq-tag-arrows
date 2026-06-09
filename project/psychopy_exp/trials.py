import numpy as np
from .targets import Target
import random
from psychopy import visual, core, event
from .utilities import display_message, send_marker, decode_flag, send_result, create_fixation
from pylsl import local_clock

class Trial:
    trial_list = []

    def __init__(self, target_list, frequencies, locations, refresh_rate, duration):
        self.targets = target_list
        self.frequencies = frequencies.copy()
        self.locations = locations.copy()
        self.refresh_rate = refresh_rate
        self.duration = duration

        # self.target_to_look = None # target corresponding to position user is told to look at
        self.target_chosen = None
        self.direction_chosen = None
        self.target_to_look_at = None
        self.trial_correct = None
        
        self.fixation = None

        # handle case for one or more targets
        if len(self.targets) == 1:
            self.direction = "centre"
        else:
            # determine which side the participant will look at if two targets
            self.direction = random.choice(["left","right"])

        # randomize frequency indices
        random.shuffle(self.frequencies)
        # randomize location indices
        random.shuffle(self.locations)

        # print(f"created trial with locations: {self.locations}")

        # assign a location to a target and the frequency with the corresponding index to that same target
        for i, target in enumerate(self.targets):
            target.frequency = self.frequencies[i] 
            target.position = self.locations[i]
            target.frames_per_cycle = self.refresh_rate // target.frequency
            target.update_position()

            # print(f"target: {target.shape} at location: {target.position} ({target.direction}) flickering at frequency: {target.frequency}")

        # calculate frames for trial
        self.total_frames = int(self.refresh_rate * self.duration)

        # def create_fixation(win, targets, direction_to_look, location=[0,0])
        # print(f"created trial with total frames: {self.total_frames}")
    
    def run_trial(self, min_time, win, trial_num, marker_queue=None, decode_active=None, decision_queue=None, results_queue=None):

        # send marker for trial start (includes text)
        if marker_queue:
            # win.callOnFlip(send_marker, marker_queue, "trial start", trial_num)
            send_marker(marker_queue, "trial start", trial_num) # send marker as soon as trial starts

        # direct participant where to look
        direction_message = f"Look at the target on the {self.direction} of the screen."
        display_message(win, direction_message)

        min_frames = int(self.refresh_rate * min_time) # no response possible before this frame is reached
        if decode_active:
            print(f"Will begin decoding after {min_time}s from stimulus onset")

        frameN = 0 # frame counter for iteration
        response = None # response
        rt = None # response time

        event.clearEvents() # clear events

        # fixation
        self.fixation = create_fixation(win, self.targets, self.direction)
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
                if target.is_on_this_frame(frameN, target.frames_per_cycle):
                    target.draw_target()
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
                if target.frequency == decision['decision']: # flickering frequency equals frequency selected by algorithm
                    # assign chosen target based on frequency
                    print(f"Target selected: {target.shape} at position: {target.position} ({target.direction}) flickering at: {target.frequency} Hz")
                    self.target_chosen = target
                    if self.target_chosen.position[0] > 0: # case where x coordinates of chosen are on the right half of screen
                        self.direction_chosen = "right"
                    else: # case where x coordinates of chosen target are on left hand of the screen
                        self.direction_chosen = "left"
                # if target direction is equal to direction told to look at in the trial
                if target.direction == self.direction:
                    self.target_to_look_at = target
                    print(f"Target to look at: {target.shape} at position: {target.position} ({target.direction}) flickering at: {target.frequency} Hz")

        self.trial_correct = True if self.direction == self.direction_chosen else False

        print(f"Trial correct: {self.trial_correct}")

        print(f"Trial duration: {clock.getTime()}")
        print(f"Number of frames in trial: {frameN}")
        # even on trials with no input, create a result at the end of the trial
        result["response"] = self.direction_chosen
        result["time_of_response"] = decision_time
        result["direction_to_look"] = self.direction
        for i, target in enumerate(self.targets):
            result[f"{target.shape}"] = {
                "position": target.position,
                "frequency": target.frequency
            }

        if results_queue is not None:
            result_to_send = {}
            result_to_send["trial"] = trial_num
            result_to_send["target_direction"] = self.direction
            result_to_send["target_frequency"] = self.target_to_look_at.frequency
            result_to_send["response"] = self.direction_chosen
            result_to_send["response_frequency"] = self.target_chosen.frequency
            result_to_send["rt"] = decision_time
            result_to_send["correct"] = self.trial_correct
            send_result(results_queue, result_to_send)

        # print(f"trial results: {result}")

        display_message(win, f"Your decision: {self.direction_chosen}\nTold to look at: {self.direction}")
        win.flip()

        return result 


    @staticmethod
    def create_trials(num_trials, trial_duration, shapes, sizes, freqs, positions, refresh_hz, win):
        """
        creates list of trials

        parameters
        ----
        num_trials: int
            number of trials to create
        """
        # initialize trial list
        trial_list = []
        for _ in range(num_trials):
            # initialize target list
            targets = []
            # create targets according to parameters
            for i, shape in enumerate(shapes):
                targets.append(Target(shape, sizes[i], win))
            # append trial to trial list
            trial_list.append(Trial(targets, freqs, positions, refresh_hz, trial_duration))
        return trial_list
    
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
        description = ""
        for i, target in enumerate(self.targets):
            description += f"Shape {i+1}: {target.shape}\nfrequency: {target.frequency}\n\
position: {target.position}\nframes per cycle: {target.frames_per_cycle}"
            if i < len(self.targets)-1:
                description += "\n"
        description += "\n"

        print(description)



