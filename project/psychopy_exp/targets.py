import numpy as np
from psychopy import visual

class Target:
    target_list = []
    def __init__(self, freq, is_cued, win, waveform, refresh_hz, size, position=[0,0]):
        self.win = win
        self.position = position
        self.direction = "centre" # default
        self.freq = freq
        self.is_cued = is_cued
        self.waveform = waveform
        self.refresh_hz = refresh_hz
        self.size = size # scaling factor

        # DERIVED ATTRIBUTES------
        # get frames per cycle
        self.frames_per_cycle = refresh_hz // freq

        # set direction label
        self.label = self.set_orientation_label()
        
        # create stimulus
        self.stim = self.create_arrow_stim()

    def draw_target(self, frameN):
        """"
        determine flickering depending on whether modulation is square wave or
        sine wave
        """
        if self.waveform == "square":
            if self.is_on_this_frame(frameN, self.frames_per_cycle):
                self.stim.draw() 
        elif self.waveform == "sine":
            opacity = 0.5 + 0.5 * np.cos(2 * np.pi * self.freq * frameN / self.refresh_hz)   
            self.stim.opacity = opacity
            self.stim.draw()

    def is_on_this_frame(self, frameN, frames_per_cycle):
        """
        on/off function for square wave modulation
        """
        # determines whether the target is on in the current frame
        half_period = int((frames_per_cycle / 2))

        # we will start counting from frame = 0 
        phase = frameN % int(frames_per_cycle)

        # return true if we are at the first half of the cycle (the ON phase)
        return phase < half_period
    
    def create_arrow_stim(self):
        """
        create arrow stimulus pointing in direction specified by self.label
        assumes units in deg
        """

        # if the stimulus is not in the centre, let it be an arrow
        if self.label != "center":
            # arrow vertices - by default, arrow points up
            arrow_vertices = [
                (-0.4, -0.5),   # bottom left of shaft
                (0.4, -0.5),    # bottom right of shaft
                (0.4, 0.2),     # upper right of shaft
                (0.7, 0.2),     # right base of arrow head
                (0.0, 0.9),     # arrow tip
                (-0.7, 0.2),    # left base of arrow head
                (-0.4, 0.2),    # upper left of shaft
            ]

            # rotation angle
            orientation_map = {
                "top": 0,
                "top right": 45,
                "right": 90,
                "bottom right": 135,
                "bottom": 180,
                "bottom left": 225,
                "left": 270,
                "top left": 315,
            }

            if self.label not in orientation_map:
                raise ValueError(f"Invalid target label for arrow: {self.label}")
            
            stimulus = visual.ShapeStim(
                win=self.win,
                vertices=arrow_vertices,
                pos=self.position,
                size=self.size,
                fillColor="white",
                lineColor="white",
                closeShape=True,
                ori=orientation_map[self.label],
                units=self.win.units,
            )
        else:
            stimulus = visual.ShapeStim
        
        return stimulus
    
    def set_orientation_label(self):
        """"
        sets orientation label which determines direction in which arrow
        is pointing
        """
        if self.position[0] < 0 and self.position[1] == 0:
            label= "left"
        elif self.position[0] < 0 and self.position[1] < 0:
            label = "bottom left"
        elif self.position[0] == 0 and self.position[1] < 0:
            label = "bottom"
        elif self.position[0] > 0 and self.position[1] < 0:
            label = "bottom right"
        elif self.position[0] > 0 and self.position[1] == 0:
            label = "right"
        elif self.position[0] > 0 and self.position[1] > 0:
            label = "top right"
        elif self.position[0] == 0 and self.position[1] > 0:
            label = "top"
        elif self.position[0] < 0 and self.position[1] > 0:
            label = "top left"
        elif self.position[0] == 0 and self.position[0] == 0:
            label= "center"

        return label
    
    # def describe_target(self):

        
    


    

    

    
