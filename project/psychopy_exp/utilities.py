from psychopy import visual, event, core, monitors
import time
from pathlib import Path
import json
from pylsl import local_clock

def define_mon(resolution, distance=57.0, width=60.0):
    mon = monitors.Monitor("myMonitor")
    mon.setWidth(width)
    mon.setDistance(distance)
    mon.setSizePix(resolution)
    return mon

def display_message(win, text, display_duration=2.0, location=(0,0), size=1.5):
    message = visual.TextStim(win, text=text, pos=location, height=size)
    message.draw()
    win.flip()
    core.wait(display_duration)

def create_fixation(win, targets, direction_to_look, location=[0,0]):
        # get location of fixation
        if len(targets) > 1:
            # take position of target on side of screen told to look at
            for target in targets:
                if direction_to_look == "left" and target.position[0] < 0: # direction to look left and target also on left
                    location = target.position
                elif direction_to_look == "right" and target.position[0] > 0: # direction to look right and target on right
                    location = target.position
            print(f"location of fixation: {location}")

        return visual.TextStim(win, text='+', color='red', height=1.0, pos=location)   


def save_results(participant_id, data, folder="results"):
    """
    saves experiment results

    parameters
    ----
    participant_id: str
        participant id
    folder: str
        name of folder where results are stored
    """

    # create folder (one folder PER participant)
    base_dir = Path(__file__).parent
    dir = base_dir / folder
    dir.mkdir(exist_ok=True)

    # file to store results
    file = dir / f"{participant_id}responses.json"
    
    
    # write .json file
    with open(file, "w") as f:
        json.dump(data, f, indent=4)
        print(f"Saved experiment responses to {file}")

def save_to_project(results, run_dir):
    file = Path(run_dir) / "results.json"

    with open(file, "w") as f:
        json.dump(results, f, indent=4)
        print(f"Saved psychopy results to {file}")


def send_marker(marker_queue, event, trial="None"):
    """"
    sends marker to queue

    paremeters
    -----
    marker_queue: queue.Queue
        marker queue
    event: str ??
        event (trial start, decision, etc)
    trial: int
        trial number
    """
    if marker_queue is None:
        return
    
    marker = {
        "timestamp": local_clock(), # LSL clock should be synced with that from the main process
        "event": event,
        "trial": trial
    }

    marker_queue.put(marker)
    print(f"Sending marker: {marker['event']}")

def send_result(results_queue, trial_result):
    if results_queue is None:
        return
    
    result = trial_result
    result["timestamp"] = local_clock()
    results_queue.put(result)
    print(f"Sending result from Psychopy")

def decode_flag(decode_active, status):
    if status not in ["start", "stop"]:
        raise ValueError("argument to update decode status must be either 'start' or 'stop'")
    if status == "start":
        decode_active.set()
        print("Started decoding")
    elif status == "stop":
        decode_active.clear()
        print("Stopped decoding")
