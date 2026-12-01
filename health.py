# Iron Ring Quest- CHE 120 Final project
"""
Iron ring quest- CHE 120 game final project
Game rules- Vy 


"""
import numpy as np 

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
    This returns the academic term according to the list position
    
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
    This lowers the players gpa if the player happens to get hit by an obstacle or a teacher
    It also determines if the player has failed or not. If the player's gpa is below 2.7 then it will return fail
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
    Add the heart bonus to the current gpa without exceeding the MAX_GPA
    
    >>> add_heart(3.7)
    '3.9'
    >>> add_heart(3.9)
    '4.0'
    
    """
# when the user collects heart, they are able to gain extra "gpa" points
#gpa can NOT exceed the maximum gpa which is 4.0
#add_heart(3.2, 0.2), this means that the user has collected one bonus heart and their new new_gpa will be 3.4
    new_gpa= gpa+ HEART_BONUS
    
    if new_gpa> GPA_MAX: 
        new_gpa=GPA_MAX
        
    new_gpa =round(new_gpa,1)
    return new_gpa

def update_time(seconds, term_index):
    """
    Check the time within the current level and if the time has reached 30 seconds
    Tell the player they have moved up to the next term 
    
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
    if seconds == TERM_LENGTH:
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
    Find a prof who has not been in the current level
    Return (prof, updated_used_prof)
    if all profs have appeared, return (None, used_profs)
    
    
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
    Determine the final gpa at the end of the game. checking if they passed or made the deans list
    
    
    """
    
    if gpa<= GPA_FAIL: 
        return "fail"
    elif gpa>= DEANS_LIST: 
        return "deans_list"
    else: 
        return "graduate"
    
def stats(term_gpas, gpa, hits, hearts):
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
    
    gpa= starting_gpa
    term_index = [0]
    seconds = 0
    hits= 0
    hearts = 0
    term_gpas=[]
    used_profs = []
    return gpa, term_index, seconds, hits, hearts, term_gpas, used_profs


if __name__=="__main__":
    print ("IRON RING QUEST-FUNCTION TESTS")
    gpa, term_index, seconds, hits, hearts, term_gpas, used_profs= reset_game()
    
    print("Starting gpa:", GPA_START)
    print ("Starting term:", current_term(term_index, TERMS))
    
    gpa, failed= lose_gpa(gpa, HIT_PENALTY)
    hits= hits+1

    print ("After a hit:", gpa)
    
    gpa= add_heart(gpa)
    hearts= hearts+1
    print ("After collecting a heart:", gpa)
    
    profs,used_profs= next_prof(term_index, used_profs)
    print ("First professor:", profs)
    
    profs, used_profs=  next_prof(term_index, used_profs)
    print ("Second professor:", profs)
    
    term_index, event= update_time(29, term_index)
    print ("After 29 seconds:", current_term(term_index, TERMS), event)
       
    term_index, event= update_time(30), term_index
    if event== "next_level": 
        term_gpas.append(gpa)
        used_profs=[]
        
        print ("NEXT LEVEL! Welcome to", current_term(term_index, TERMS))
        
        gpa= 2.6 
        gpa,failed= lose_gpa(gpa, HIT_PENALTY)
        print ("Failed after hit:", failed)
        if failed == True: 
            gpa, term_index= restart_level(gpa, term_index)
        
        print ("GPA afer restarting:", gpa)
        print ("Term after restarting:", current_term(term_index, TERMS))
        
        print ("Sample statistic:", stats(term_gpas, gpa, hits, hearts))
    
        gpa, term_index, hits, hearts, term_gpas, used_profs = reset_game()
        for level in range(len(TERMS)): 
            term_index, event = update_time(TERM_LENGTH, term_index)
            term_gpas.append(gpa)
            if event == "next_level":
                used_profs=[]
            elif event== "won":
                print ("CONGRATULATIONS!! You earned your iron ring!")
                print("Final result:", final_rank(gpa))
                
                
        assert 