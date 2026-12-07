"""
Iron ring quest- CHE 120 game final project
Group members: Anuva Nath (Aj), Vy Nguyen (Vy), Naomi Aririguzo (Ada)
# Aj  - setting up the game, the student, the obstacles and the main game loop
# Vy  - the game rules, so the GPA, terms, professors, final rank and stats
# Ada(AA) - the screens, so the top bar, the level up popup, and the title, game over and graduation screens

# Controls: space or the up arrow to jump, the down arrow to duck, R to restart and Esc to quit
"""
import pygame
import random
import numpy as np
import os

pygame.init()

'''
(Aj) this plays the background music on a loop for the whole game, -1 means it repeats forever and 0.3 keeps it
quiet, and if the music file is missing or the computer has no sound it just skips it so the game still runs
'''
pygame.mixer.init()
try:
    pygame.mixer.music.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Music_game_sound.mp3"))
    pygame.mixer.music.set_volume(0.3)
    pygame.mixer.music.play(-1)
except pygame.error:
    pass

# screen size
width = 900
height = 500
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Iron Ring Quest")
fps = 60

# colours
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (255, 215, 0)
SKY = (135, 200, 235)
GRASS = (90, 160, 70)
DASH = (60, 120, 50)

# fonts
font = pygame.font.SysFont(None, 32)
small = pygame.font.SysFont(None, 22)
big = pygame.font.SysFont(None, 72)

folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Images") #so pictures load on any laptop
def load(name, size):
    try:
        pic = pygame.image.load(os.path.join(folder, name)) #looks in the Images folder next to this file
        return pygame.transform.scale(pic, size)
    except (FileNotFoundError, pygame.error):
        return None
        
sizes = {
    "goose": (95, 36),
    "flyer": (80, 46),
    "manager": (45, 70),
    "ion": (150, 44),
    "professor": (52, 75),
    "heart": (32, 30),
    "ring": (52, 46),
}

shades = {
    "goose": (230, 230, 230),
    "flyer": (180, 180, 180),
    "manager": (40, 40, 120),
    "ion": (0, 90, 200),
    "professor": (150, 0, 150),
    "heart": (230, 30, 60),
    "ring": (200, 200, 210),
}

# student pictures
run1 = load("student_run1.png", (54, 80))
run2 = load("student_run2.png", (54, 80))
jumping = load("student_jump.png", (54, 80))
crouch = load("student_duck.png", (56, 48))

# obstacle, heart and ring pictures
pics = {}
for kind in sizes:
    pics[kind] = load(kind + ".png", sizes[kind])

background = load("background.png", (width, height))

# second flying goose picture, so its wings flap
flap = load("flyer2.png", sizes["flyer"])

# (Aj) the 4 professor pictures, and the pictures for the title, game over and graduation screens
# Pendar Mahmoudi, Milad Kamkar, Leonardo Simon, Ahmad Ghavami

profs = [load("prof" + str(i) + ".png", sizes["professor"]) for i in range(1, 5)]
profs = [p for p in profs if p is not None] #only keeps the ones that loaded
title_pic = load("title.png", (width, height))
over_pic = load("gameover.png", (width, height))
win_pic = load("graduation.png", (width, height))

'''
The variables below are assigned to a certain value and it will stay like this through out the game. 
These variables are set in values, and these would be used through out the functions for the game rules

The players will start with a 4.0 GPA and they must complete each term within 30 second and they would have to avoid the obstacles at the same time. 
They have to avoid items such as geese, ION trains, bad managers, etc...

If the players hit any obstacles, they will get a penalty and lose parts of their gpa, this will lower their gpa by 0.2. Even so, their GPA can not be less than 2.5. 
If their GPA has reached 2.5, then they failed and wll have to restart the level and their GPA will restart to 4.0. 
If the players collect any hearts, this will add bonus to their gpa, bring it up 0.2 per hearts earned.
Even so, the players GPA can not exceed 4.0. Each term will contain 3 professors
The game will keep track of which professor has appeared before in the level to avoid repetetion

This program will use several function to manage the game, this would include things like updating the term for each round, keeping track of the gpa
checking the timer and moving you up a level, selecting professors, and restarting levels if you have failed

At the end, there are also things that records your final gpa and concludes all your final stats like how much hearts you collected or if you made the deans list
'''

# game settings (assigned/ set values)

GPA_START = 4.0
GPA_MAX = 4.0
GPA_FAIL = 2.5
HIT_PENALTY = 0.2
HEART_BONUS = 0.2
DEANS_LIST = 3.7
TERM_LENGTH = 30
TERMS = ["1A", "1B", "2A", "2B", "3A", "3B", "4A", "4B"]

# Each term (levels) has three professors
PROFS = {
    "1A": ["Calculus Prof", "Chemistry Prof", "Programming Prof"],
    "1B": ["Linear Algebra Prof", "Physics Prof", "Bio Prof"], 
    "2A": ["Statistic Prof", "Material Prof", "Material Balance Prof"],
    "2B": ["Fluids Prof", "Organic Chem Prof", "Differential equations Prof"], 
    "3A": ["Heat Transfer Prof", "Kinetic Prof", "Economics Prof" ], 
    "3B": ["Mass Transfer Prof", "Process Control Prof", "Safety Prof"],
    "4A": ["Reactor design Prof", "Mechanics Prof", "Ethics Prof"], 
    "4B": ["Optimzation Prof", "Capstone Prof", " English Prof"]
    }
OBSTACLES= ["Geese", "ION TRAIN", "BAD MANAGERS"]

gpa = GPA_START
term_index= 0

def current_term(term_index, TERMS):
    """
   (Vy) This returns the academic term according to the list position
   This depends on the variable that was already assigned, we are just looking for its index
   The variable term was already assigned as a list from before and there are total of 7 term
   You can find the current term based of the list
    
    >>> current_term(0, TERMS )
    '1A'
    >>> current_term(3, TERMS)
    '2B'
    """
# return the term name of the given index 
    if type(term_index) != int:
        return None
    if term_index <0 or term_index>= len(TERMS): 
        return None
    term_name = TERMS[term_index]
    return term_name 

def lose_gpa (gpa, HIT_PENALTY):
    """
   (Vy) 
    This lowers the players gpa if the player happens to get hit by an obstacle or a teacher
    It also determines if the player has failed or not. If the player's gpa is below 2.7 then it will return fail
    if the new gpa is lower than the fail gpa, the the failed will be true or else the statement will be false
    This will then return the new gpa, and if the player has failed or not
    
    Return (new_gpa, failed)
    
    >>> loses_gpa(4.0, 0.2)
    '(3.8, False)'
    
    >>> loses_gpa (3.0, 0.8)
    '(2.2, True)'
    
    """
# For every hit or obstacle fail, a penalty will be taken of the gpa
# gpa can't fall below zero
    new_gpa= gpa- HIT_PENALTY
    if new_gpa<2.5: 
        
        new_gpa= 2.5
    
    new_gpa= round(new_gpa, 1)
    
    if new_gpa<= GPA_FAIL:
        failed= True
    else: 
        failed= False
    return new_gpa, failed
    

def restart_level (gpa, term_index):
    
    """
(Vy) 
This function is to restart the level if the player's gpa is below the GPA_FAILED
If the gpa is below the failing gpa, then the player would have to restart the level and restart their 30 secind timer 
ALong with their GPA, their gpa will get reset to the GPA_START
Retore the players GPA to 4.0 without changing the current term if they have failed

    >>> restart_level(2.4,2)
    YOU FAILED! You must restart term 1B
    (4.0,2)

    """

#if your gpa falls below 2.5, you must restart the level because it it considered a fail in the real world
# the gpa will return to the start to the original gpa but you must redo the level
    if gpa <= GPA_FAIL: 
        print ("YOU FAILED! You must restart term",TERMS[term_index])
        gpa=GPA_START
    
    return gpa,term_index

def add_heart(gpa): 
    """
    (Vy)
    This function add the heart bonus to the current gpa when the player has collected the heart bonus
    This is also to make sure that it does not exceed the MAX_GPA
    If the GPA adds to more than the max_gpa, the new GPA will just turn into MAX_GPA
    
    >>> add_heart(3.7)
    '3.9'
    >>> add_heart(3.9)
    '4.0'
    
    """
# when the user collects heart, they are able to gain extra "gpa" points
#gpa can not bemore then the maximum gpa which is 4.0
#add_heart(3.2, 0.2), this means that the user has collected one bonus heart and their new  will be 3.4
    
    new_gpa= gpa+ HEART_BONUS
    
    if new_gpa> GPA_MAX: 
        new_gpa=GPA_MAX
        
    new_gpa =round(new_gpa,1)
    return new_gpa

def update_time(seconds, term_index):
    """
    (Vy)Check the time within the current level and if the time has reached 30 seconds
    Tell the player they have moved up to the next term 
    Determing if the player is currently playing or is it the end of the level

    When the second is 29, the player is currently still playing
    And when the second reaches 30, then the player have completed the current level and can now go to the next term. A message will appear
    
    >>>update_time(29, 0)
    (0, 'playing')
    
    >>> update_time (30, 3)
    (3,'next_level')
    "NEXT LEVEL! Welcome to term 2B"
    
    """
    
# This function checks the time within the current level and return what is happening at the current moment
    if type(seconds) != int:
        return None
    if type(term_index) != int :
        return None 
    if seconds<0 or term_index< 0 or term_index>= len(TERMS): 
        return None 

# if seconds is less thn 30s, the function will return this to the main program as playing
    if seconds < TERM_LENGTH:
        return term_index, "Playing"
# after 30 seconds pass, the term will be + 1 and the user will have moved up to the next term (V)
    if seconds >= TERM_LENGTH:
        new_term_index= term_index +1
    
# if the new term index is bigger than the length of the TERMS, then the user have successfully finished all the levels and won the game
# if the term index is equal to the new term index then the user is able to move up a level 
  
        
    if new_term_index>= len(TERMS):
            print ("CONGRATULATIONS!! You earned your iron ring!")
            return term_index, "won"
    else:
            term_index= new_term_index
        
            print ("NEXT LEVEL! Welcome to term ", TERMS[term_index])
            
            return term_index, "next_level"
    
    return term_index
        
def next_prof (term_index, used_profs):
    """
    (Vy)
    Find a prof who has not been in the current level
    if the profs has been in the level before, it will return a new prof to the current level
    This is made to reduce duplicate and prevent the game from feeling boring
    
    Return (prof, updated_used_prof)
    if all profs have appeared, return (None, used_profs) since there will be no one else to return
    
    """
#this function will find a professor that has not yet appeared in the current level (term )
    
    if type (term_index) !=int: 
        return None
    term_name= current_term(term_index, TERMS)
    if term_name is None: 
        return None, used_profs
    prof_this_term= PROFS[term_name]
    for profs in prof_this_term: 
        if profs not in used_profs: 
            used_profs.append(profs)
            return profs, used_profs
    return None, used_profs

def final_rank(gpa):
    """
    (Vy)
    This function is at the end of the game, where the final gpa will be checked
    Determine the final gpa at the end of the game
    checking if they passed or made the deans list
    """
    
    if gpa<= GPA_FAIL: 
        return "fail"
    elif gpa>= DEANS_LIST: 
        return "deans_list"
    else: 
        return "graduate"
    
def stats(term_gpas, gpa, hits, hearts):
    """
    (Vy)
    This function is to find the average and lowest gpa during the game
    This also returns the hearts that were collected through out the game. 
    """
    if len(term_gpas)== 0 :
        recorded_gpas= [gpa]
    else: 
        recorded_gpas= term_gpas 
    gpa_array = np.array(recorded_gpas)
    average_gpa = round(float(np.mean(gpa_array)), 2)
    lowest_gpa = float(np.min(gpa_array))
    
    results = {"average_gpa": average_gpa, 
               "lowest_gpa":lowest_gpa, 
               "hearts": hearts}
    return results       
        
def reset_game(starting_gpa):
    """
    (Vy)
    This function is to reset the game into its original starting_gpa
    For all the variables, it will be reseted to the beginning of the game
    Returning the starting values for term_index, hits, hearts, term_gpas, used_profs etc
    """
    gpa= starting_gpa
    term_index = 0
    seconds = 0
    hits= 0
    hearts = 0
    term_gpas=[]
    used_profs = []
    return gpa, term_index, seconds, hits, hearts, term_gpas, used_profs

SCREEN_WIDTH = 900 
SCREEN_HEIGHT = 400 
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT) #tuple, the size never changes 
FPS = 60 
GROUND_Y = 330 
PLAYER_SIZE = (50,80) 
PLAYER_DUCK_SIZE = (50,45) 


#Colours-tuples of red green and blue- AA
#tuples are used because the colours should never be changing- AA
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (230, 180, 40) 
GREEN = (40, 170, 70)
YELLOW = (230, 190, 30)
RED = (210, 50, 50)
SKY = (200, 230, 255)

#Controls-AA
JUMP_KEYS = {pygame.K_SPACE, pygame.K_UP}
DUCK_KEYS = {pygame.K_DOWN}

SHOW_HITBOXES = False
SOUND_ON = False 

GPA_START = 4.0 
GPA_MAX = 4.0  
GPA_FAIL = 2.5 
HIT_PENALTY = 0.2 
HEART_BONUS = 0.2 
DEANS_LIST = 3.7 

#Terms(list of strings)-AA
TERMS = ["1A", "1B", "2A", "2B", "3A", "3B", "4A", "4B"]
TERM_LENGTH = 30 #seconds per term we have 8 terms so * 30 secs = 4 minutes 
#End screen message(dict)-AA
RANK_MESSAGES = {"deans_list": "Dean's List! You earned your Iron Ring!",
                "graduate": "You graduated and earned your Iron Ring!", 
                "fail": "GPA too low. Back to 1A!", 
                }

#Speed- AA
START_SPEED = 6 #this is how fast obstacles move in 1A(pixels per frame)
SPEED_INCREASE = 1 # extra speed added every new term

#buidling a list with one speed per term using a loop, so 1A is 6,
#1B is 7 and so on up to 4B-AA
TERM_SPEEDS = []
for term_number in range(len(TERMS)):
    TERM_SPEEDS.append(START_SPEED + term_number * SPEED_INCREASE)
    
    
def get_speed(term_index):
    '''
    (int) -> int

    This function gives back how fast obstacles move during a term,
    where 0 is 1A and 7 is 4B.
    
    >>>get_speed(0)
    6
    >>>get_speed(7)
    13
    >>>get_speed(20)
    None
    '''
    if type(term_index) != int:
        return None #term index is supposed to be an int
    if term_index < 0 or term_index >= len(TERM_SPEEDS):
        return None # only 0 to 7 are real terms- AA
    return TERM_SPEEDS[term_index]
#Code Tests for settings.py- AA
if __name__ == "__main__":
    out = get_speed(0)
    print(out)
    out_2 = get_speed(7)
    print(out_2)
    out_3 = get_speed(20)
    print(out_3)
    out_4 = get_speed("1A")
    print(out_4)
    out_5 = pygame.K_SPACE in JUMP_KEYS
    print(out_5)
    out_6 = RANK_MESSAGES["graduate"]
    print(out_6)

    
#(Ada) - screens
#Everything the player SEES on top of the game: the term
#the gpa and the timer in the corner and the "level up" popup when a new term starts.-AA

import pygame
                        
#Fonts can only be made after pygame.init so we make them the first time and kind of reference them when needed by saving them here
_fonts = {}


def get_font(size):
    '''
    (int) -> pygame.font.Font

    This function returns a font of the given size, making it only once and reusing it.
    
    >>>get_font(32)
    <pygame.font.Font object>
    '''
    if type(size) != int:
        return None
    if size not in _fonts:
        _fonts[size] = pygame.font.SysFont(None, size)
    return _fonts[size]


def format_time(seconds):
    '''
    (int)-> str

    This function turns a number of seconds into a minutes:seconds for the on scrreen timer.
    
    >>>format_time(65)
    '1:05'
    >>>format_time(9)
    '0:09'
    >>>format_time(240)
    '4:00'
    '''
    if type(seconds) != int:
        return None #seconds is an int
    minutes = seconds // 60  
    leftover = seconds % 60 
    # Add a 0 in front of a single digit second so 5 seconds shows as "0:05" not "0:5" - AA
    if leftover < 10:
        seconds_text = "0" + str(leftover)
    else:
        seconds_text = str(leftover)
    return str(minutes) + ":" + seconds_text 



def gpa_colour(gpa):
    '''
    (float)-> tuple

    This functions picks a colour of the GPA text so the player can tell at a glance if they are safe(green)
    okay(yellow) or close to failing (red)
    
    >>>gpa_colour(3.2)
    (230, 190, 30)
    >>>gpa_colour(3.8)
    (40, 170, 70)
    >>>gpa_colour(2.7)
    (210, 50, 50)
    '''
    if type(gpa) != float:
        return None #gpa is float
    if gpa >= DEANS_LIST:
        return GREEN
    elif gpa >= 3.0:
        return YELLOW
    else:
        return RED

    
    
def draw_hud(screen, term, gpa, seconds):
    '''
    (pygame.Surface, str, float, int) -> None

    This function draws the current term, GPA and play time in the top left corner. main.py calls this once every frame
    
    >>>draw_hud(screen,"2A", 3.6, 75)
    (draws Term: 2A, GPA: 3.6, and Time: 1:15)
    '''
    font = pygame.font.SysFont(None, 32)
    lines = [("Term: " + term, BLACK, 15),
             ("GPA: " + str(gpa), gpa_colour(gpa), 45),
             ("Time: " + format_time(seconds), BLACK, 75)]
    for text, colour, y in lines:
        screen.blit(font.render(text, True, colour), (15, y))
    return None 


class LevelUpPopup:
    '''
    This shows the new term (like "2A!") for 2 seconds. A set remebers which terms were
    already shown so each popup only appears once
    '''
    
    def __init__(self):
        '''
        (LevelUpPopup) -> None

        This sets up a popup that will not show yet.
        
        >>>popup = LevelUpPopup()
        '''
        self.term = ""
        self.frames_left = 0
        self.shown_terms = set()
    
    def start(self, term):
        '''
        (LevelUpPopup, str) -> bool

        This starts the popup for a new term. False if that term already showed.
        
        >>>popup.start("1B")
        True
        '''
        if term in self.shown_terms:
            return False
        self.shown_terms.add(term)
        self.term = term
        self.frames_left = 2 * FPS
        return True 
    
    def draw(self, screen):
        '''
        (LevelUpPopup, pygame.Surface) -> None

        This counts down one frame and draws the popup while time is left
        main.py calls this every frame.
        
        >>>popup.draw(screen)
        '''
        if self.frames_left > 0:
           self.frames_left -= 1
           font = pygame.font.SysFont(None, 120)
           text = font.render(self.term + "!", True, GOLD)
           box = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
           screen.blit(text, box)
        return None



if __name__ == "__main__" :
    out = format_time(65)
    print(out)
    out_2 = format_time(9)
    print(out_2)
    out_3 = format_time("hi")
    print(out_3)
    out_4 = gpa_colour(3.8)
    print(out_4)
    out_5 = gpa_colour(2.7)
    print(out_5)
    popup = LevelUpPopup()
    out_6 = popup.start("1B")
    print(out_6)
    out_7 = popup.start("1B")
    print(out_7)
    
#End of AA
 

'''
(Aj) these are the numbers that control how everything moves
>>> ground : int
where the ground is, in pygame y = 0 is the top of the screen so the ground is near the bottom
>>> gravity : float
this gets added to how fast the student is falling every frame, and its what makes the jump come back down
>>> power : int
how fast the student goes up when they jump, its negative because going up is negative y in pygame
>>> drop : float
extra gravity when you hold down in the air so you fall faster
>>> shield : int
how long (in ms) the student cant get hit again after they get hit, without this one obstacle would
take GPA off every frame its touching the student
>>> stand, low : tuple[int, int]
the size of the student when they're running and when they're ducking, ducking is shorter so the flying geese go over
'''

ground = 420
gravity = 0.9
power = -17
drop = 1.5
shield = 1000
stand, low = (54, 80), (56, 48)

'''
(Aj) these keep track of everything while you play, and reset() puts them all back at the start of every game
>>> page : str
which screen the game is on, "title", "playing", "over" (you failed) or "win" (you graduated)
>>> player : pygame.Rect
the student's box, its used to draw the student and to check if they hit something
>>> vel : float
how fast the student is going up or down, negative means going up and positive means falling
>>> grounded, ducking : bool
if the student is on the ground (so they cant jump again in the air) and if they're ducking
>>> safe : int
the time (in ms) when the student can get hit again
>>> speed : int
how many pixels everything moves left every frame, it goes up by 1 every term
>>> things : list[dict]
every obstacle, heart and ring on the screen, each one is a dictionary with its "kind", its "box",
and a "label" which is only for professors and is their name
>>> dist, gap : int
how far the screen moved since the last obstacle, and how far it has to move before the next one
>>> queue, times : list
the professors waiting to come in, and the times (in seconds) when this term's professors come in
>>> popup : int
how many frames are left to show the "2A!" popup, 120 frames is 2 seconds
>>> scroll : int
how far the game has moved in total, its used to move the background
>>> start, term_start, end : int
when the game started, when this term started and when the game ended (all in ms)
>>> ending : bool
this is True once 4B is done and the Iron Ring is coming, so no more obstacles get made
>>> rank, results
the final rank and the stats for the end screen
'''

page = "title"
player = pygame.Rect(100, ground - 80, 54, 80)
vel, grounded, ducking, safe = 0, True, False, 0
speed, things, dist, gap = 6, [], 0, 300
queue, times, popup, scroll = [], [], 0, 0
start, term_start, end = 0, 0, 0
ending, rank, results = False, None, None

'''
(Aj) this function starts a new game from 1A, it uses reset_game() for the GPA and the counters and then puts
everything else back to how it started, and if you fail it also comes back here so you restart from 1A
'''

def reset():
    global gpa, term_index, seconds, hits, hearts, term_gpas, used_profs
    global player, vel, grounded, ducking, safe, speed, things, dist, gap
    global queue, times, popup, scroll, start, term_start, ending, rank, results

    gpa, term_index, seconds, hits, hearts, term_gpas, used_profs = reset_game(GPA_START)
    player = pygame.Rect(100, ground - 80, 54, 80)
    vel, grounded, ducking, safe = 0, True, False, 0
    speed, things, dist, gap = 6, [], 0, 300
    queue, times, popup, scroll = [], pick_times(), 120, 0 #popup is 120 so "1A!" shows up at the start
    start = term_start = pygame.time.get_ticks()
    ending, rank, results = False, None, None

'''
(Aj) this function picks a random time for each of the 3 professors to come in during the term (between 4 and 26 seconds)
so each one only shows up once, and it returns the times from earliest to latest
'''

def pick_times():
    return sorted(random.uniform(4, TERM_LENGTH - 4) for i in range(3))

'''
(Aj) this function moves the student every frame, if you hold space or up the student jumps (only from the ground),
and if you hold down they duck which makes their box shorter but keeps their feet on the ground, then gravity
pulls them down until they land
>>> keys : list
the keys that are being held down, from pygame.key.get_pressed()
'''

def move(keys):
    global vel, grounded, ducking
    down = keys[pygame.K_DOWN]

    if (keys[pygame.K_SPACE] or keys[pygame.K_UP]) and grounded and not ducking:
        vel = power #this makes the student jump
        grounded = False

    if (down and grounded) != ducking: #this only changes the size when they switch between ducking and standing
        ducking = down and grounded
        bottom = player.bottom #this saves where the feet are so they stay on the ground
        player.size = low if ducking else stand
        player.bottom = bottom

    vel += gravity
    if down and not grounded:
        vel += drop #they fall faster if you hold down in the air
    player.y += int(vel)

    if player.bottom >= ground: #this stops them from falling through the ground
        player.bottom = ground
        vel = 0
        grounded = True

'''
(Aj) this function makes a new obstacle, heart or ring as a dictionary, flying geese go at head height,
if theres a y it goes there and everything else goes on the ground
>>> make("goose", 910)["kind"]
'goose'
'''

def make(kind, x, y=None, label=None):
    box = pygame.Rect(x, 0, sizes[kind][0], sizes[kind][1])
    if y is not None:
        box.bottom = y
    elif kind == "flyer":
        box.bottom = ground - 50
    else:
        box.bottom = ground
    return {"kind": kind, "box": box, "label": label}

'''
(Aj) this function makes a new obstacle once the screen has moved far enough, it picks a random one (goose is
in the list twice so it shows up more and ION trains only start in 2A) and if a professor is waiting they come in instead
then it picks how far away the next one is, 45 * speed is about how far the screen moves during one jump so theres
always room to land, and the extra random space gets smaller every term so the obstacles come faster
theres also a 20% chance of a heart in the gap, either on the ground or up high
'''

def spawn():
    global dist, gap
    dist += speed
    if dist < gap:
        return

    options = ["goose", "goose", "flyer", "manager"]
    if term_index >= 2: #2A
        options.append("ion")
    kind, label = random.choice(options), None
    if queue:
        kind, label = "professor", queue.pop(0)
    things.append(make(kind, width + 10, label=label))

    gap = 45 * speed + sizes[kind][0] + random.randint(0, max(100, 450 - term_index * 45))
    dist = 0

    if random.random() < 0.2:
        things.append(make("heart", width + 10 + sizes[kind][0] + gap // 2, random.choice([ground - 10, ground - 120])))

'''
(Aj) this function checks the term timer and the professors, it uses update_time() and when a new term starts
it saves the GPA for the stats at the end, restarts the 30 seconds, speeds up, picks new professor times and
shows the popup, and after 4B it stops the obstacles and sends in the Iron Ring
when its time for a professor it gets the next one from next_prof() and puts them in the queue
'''

def check_term(now):
    global term_index, used_profs, term_start, speed, times, popup, ending
    result = update_time(int((now - term_start) // 1000), term_index)
    if result:
        term_index, event = result
        if event == "next_level":
            term_gpas.append(gpa)
            used_profs, term_start, times, popup = [], now, pick_times(), 120
            speed += 1
        elif event == "won":
            term_gpas.append(gpa)
            ending = True
            things.append(make("ring", width + 250, ground - 10))
            return

    if times and (now - term_start) / 1000 >= times[0]:
        times.pop(0)
        name, used_profs = next_prof(term_index, used_profs)
        if name:
            queue.append(name.strip())

'''
(Aj) this function checks what the student is touching and returns which page is next, the boxes get made a bit
smaller first (inflate) so it only counts if they actually overlap
hearts make the GPA go up with add_heart(), obstacles make it go down with lose_gpa() unless the shield is on,
and the ring ends the game, and if the ring goes past without being caught the game still ends
'''

def check_hits(now):
    global gpa, hits, hearts, safe, rank, results, end
    body = player.inflate(-10, -6)
    caught = False #this turns True if the student catches the ring
    for thing in things[:]:
        if not body.colliderect(thing["box"].inflate(-8, -8)):
            continue
        if thing["kind"] == "ring":
            caught = True
        elif thing["kind"] == "heart":
            gpa = add_heart(gpa)
            hearts += 1
            things.remove(thing)
        elif now >= safe:
            gpa, failed = lose_gpa(gpa, HIT_PENALTY)
            hits += 1
            safe = now + shield
            if failed:
                return "over"

    if caught or (ending and not any(t["kind"] == "ring" for t in things)):
        rank = final_rank(gpa)
        results = stats(term_gpas, gpa, hits, hearts)
        end = now
        return "win"
    return "playing"

'''
(Aj) this function draws everything while you're playing, the background and the lines on the ground loop
around with % so they keep scrolling (the background moves slower so it looks further away)
then it draws every obstacle (or its box), the professor names and the student, the student flashes after
they get hit by skipping every other 100 ms, and the running pictures switch every 150 ms
'''

def draw_game(now):
    if background:
        screen.blit(background, (0, 0)) #the campus picture stays still and everything else moves past it
    else:
        screen.fill(SKY)
        pygame.draw.rect(screen, GRASS, (0, ground, width, height - ground))
        for i in range(0, width + 60, 60):
            pygame.draw.line(screen, (60, 120, 50), (i - scroll % 60, ground + 15), (i - scroll % 60 + 25, ground + 15), 3)

    for thing in things:
        kind, box = thing["kind"], thing["box"]
        pic = flap if kind == "flyer" and flap and (now // 150) % 2 == 0 else pics[kind]
        
        if kind == "professor" and profs:  #each prof always gets the same one of the 4 pictures
            pic = profs[sum(ord(c) for c in thing["label"]) % len(profs)]
        if pic:
            screen.blit(pic, box)
        elif kind == "ring":
            pygame.draw.circle(screen, shades[kind], box.center, 25, 6)
        else:
            pygame.draw.rect(screen, shades[kind], box)
        if thing["label"]:
            name = small.render(thing["label"], True, WHITE)
            screen.blit(name, name.get_rect(midbottom=(box.centerx, box.top - 5)))
            
    panel = pygame.Surface((150, 92), pygame.SRCALPHA) #a see-through white box so the top bar is easy to read over the picture
    pygame.draw.rect(panel, (255, 255, 255, 190), (0, 0, 150, 92), border_radius=8)
    screen.blit(panel, (6, 8))
    
    if now < safe and (now // 100) % 2 == 0:
        return
    if ducking:
        pic = crouch
    elif not grounded:
        pic = jumping
    else:
        pic = run1 if (now // 150) % 2 == 0 else run2
    if pic:
        screen.blit(pic, player)
    else:
        pygame.draw.rect(screen, (255, 200, 0), player)

'''
(Aj) these draw the title, game over and graduation screens, write() puts a line of text in the middle of
the screen at whatever height you give it, and the end screens use the RANK_MESSAGES from the settings
'''

def write(text, y, colour=WHITE, size=None, x=None):
    words = (size or font).render(text, True, colour)
    screen.blit(words, words.get_rect(center=(x if x is not None else width // 2, y)))

def draw_title():
    if title_pic: #the title picture already says press space to start
        screen.blit(title_pic, (0, 0))
        return
    screen.fill((30, 30, 60))
    write("IRON RING QUEST", 150, WHITE, big)
    write("Space / Up = jump     Down = duck", 280)
    write("Press SPACE to start", 380, GOLD)

def draw_over(gpa, term_name):
    if over_pic: #the GPA goes in the empty box on the game over picture
        screen.blit(over_pic, (0, 0))
        write(str(gpa) + " in " + term_name, 257, (60, 40, 20), font, 597)
        return
    screen.fill((60, 0, 0))
    write(RANK_MESSAGES["fail"], 150, WHITE, font)
    write("GPA dropped to " + str(gpa) + " in " + term_name, 250)
    write("Press R to restart from 1A", 350, GOLD)

def draw_win(gpa, rank, total, results):
    if win_pic: #the stats go in the 5 empty boxes on the graduation picture
        screen.blit(win_pic, (0, 0))
        if rank != "deans_list": #the picture says Dean's List, so cover it if they only graduated
            pygame.draw.rect(screen, (31, 35, 62), (420, 130, 220, 33), border_radius=6)
            write("GRADUATED", 147, (250, 205, 60), font, 530)
        brown = (60, 40, 20)
        write(str(gpa), 190, brown, font, 619)
        write(format_time(int(total)), 222, brown, font, 619)
        write(str(results["average_gpa"]), 254, brown, font, 619)
        write(str(results["lowest_gpa"]), 287, brown, font, 619)
        write(str(results["hearts"]), 320, brown, font, 619)
        return
    screen.fill((20, 50, 30))
    write(RANK_MESSAGES[rank], 130, WHITE, font)
    write("Final GPA: " + str(gpa) + "     Time: " + format_time(int(total)), 220)
    write("Average GPA: " + str(results["average_gpa"]) + "    Lowest GPA: " + str(results["lowest_gpa"])
          + "    Hearts: " + str(results["hearts"]), 270)
    write("Press R to play again", 380, GOLD)

'''
(Aj) this is the main game loop and it runs 60 times a second, Esc or closing the window quits, space starts
the game from the title screen, and R restarts from 1A after the game is over
while you're playing it moves the student, checks the term, makes obstacles, moves everything left, deletes
anything that went off the screen, checks for hits, then draws the game, the top bar and the popup
'''

def main():
    global page, scroll, popup, things
    clock = pygame.time.Clock()
    level_popup = LevelUpPopup()
    running = True

    while running:
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif event.type == pygame.KEYDOWN:
                if (page == "title" and event.key == pygame.K_SPACE) or (page in ("over", "win") and event.key == pygame.K_r):
                    reset()
                    level_popup = LevelUpPopup() #a new popup every game so "1A!" shows again after a restart
                    page = "playing"

        if page == "title":
            draw_title()

        elif page == "playing":
            move(pygame.key.get_pressed())
            scroll += speed
            if not ending:
                check_term(now)
                spawn()
            for thing in things:
                thing["box"].x -= speed
            things = [t for t in things if t["box"].right > 0] #this deletes anything that went off the screen
            page = check_hits(now)

            term_name = current_term(term_index, TERMS)
            if popup == 120:      #a new term just started
                level_popup.start(term_name)
                popup = 0
            draw_game(now)
            draw_hud(screen, term_name, gpa, int((now - start) // 1000))
            level_popup.draw(screen)

        elif page == "over":
            draw_over(gpa, current_term(term_index, TERMS))

        elif page == "win":
            draw_win(gpa, rank, (end - start) / 1000, results)

        pygame.display.flip()
        clock.tick(fps)

    pygame.quit()

if __name__ == "__main__":
    main()
