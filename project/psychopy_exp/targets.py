import numpy as np
from psychopy import visual

class Target:
    target_list = []
    def __init__(self, shape, size, win, position=[0,0]):
        self.shape = str(shape)
        self.size = size
        self.win = win
        self.position = position
        self.direction = "centre" # default
        # self.refresh_rate = refresh_rate
        
        if self.shape == "square":
            self.stim = visual.Rect(
                self.win,
                width=self.size[0],
                height=self.size[1],
                pos=self.position,
                fillColor="white",
            )
        elif self.shape == "circle":
            self.stim = visual.Circle(
                win=self.win,
                radius=self.size,
                pos=self.position,
                fillColor="white"
            )
        elif self.shape == "triangle":
            self.stim = visual.Polygon(
                win=self.win,
                edges=3,
                radius=self.size,
                pos=self.position,
                fillColor="white"
            )
        else:
            raise ValueError(f"Unsupported shape: {self.shape}")

        Target.target_list.append(self)
    
    def update_position(self):
        if self.shape == "square":
            self.stim = visual.Rect(
                self.win,
                width=self.size[0],
                height=self.size[1],
                pos=self.position,
                fillColor="white",
            )
        elif self.shape == "circle":
            self.stim = visual.Circle(
                win=self.win,
                radius=self.size,
                pos=self.position,
                fillColor="white"
            )
        elif self.shape == "triangle":
            self.stim = visual.Polygon(
                win=self.win,
                edges=3,
                radius=self.size,
                pos=self.position,
                fillColor="white"
            )
        if self.position[0] > 0:
            self.direction = "right"
        elif self.position[0] < 0:
            self.direction = "left"

    def draw_target(self):
        self.stim.draw()
        # if self.shape == "square":
        #     visual.Rect(
        #         self.win,
        #         width=self.size[0],
        #         height=self.size[1],
        #         pos=self.position,
        #         fillColor="white",
        #     ).draw()
        # elif self.shape == "circle":
        #     visual.Circle(
        #         win=self.win,
        #         radius=self.size,
        #         pos=self.position,
        #         fillColor="white"
        #     ).draw()
        # elif self.shape == "triangle":
        #     visual.Polygon(
        #         win=self.win,
        #         edges=3,
        #         radius=self.size,
        #         pos=self.position,
        #         fillColor="white"
        #     ).draw()

    def is_on_this_frame(self, frameN, frames_per_cycle):
        # determines whether the target is on in the current frame
        half_period = int((frames_per_cycle / 2))

        # we will start counting from frame = 0 
        phase = frameN % int(frames_per_cycle)

        # return true if we are at the first half of the cycle (the ON phase)
        return phase < half_period


        
    


    

    

    
