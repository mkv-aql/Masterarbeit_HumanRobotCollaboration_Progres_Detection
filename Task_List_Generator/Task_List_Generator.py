# -*- coding: utf-8 -*-
"""
This code is responsible for the task list regeneration.
When defining this class, enter the:
    -- task list
    -- number of the tasks from the beginning stays the same
    -- number of the tasks from the end stays the same
    as arguments.
"""
import random

class Task_list():
    
    def __init__(self,task_list_original,no_same_beginning=0,no_same_ending=0,randomize=False):
        
        # Task List regeneration
        # Done two times to be sure 
        self.org_task_list         = task_list_original
        self.first_regenerated     = self.task_regenerator(task_list_original,no_same_beginning,no_same_ending,randomize)
        self.task_list_regenerated = self.task_regenerator(self.first_regenerated,no_same_beginning,no_same_ending,randomize)
        
    def task_regenerator(self,task_list_org,same_order_beginning,same_order_ending,randomize):
        
        """
        -This function takes the original task list as a string array
        creates the task list in a random order.
        -You can specify the tasks from the beginning and the end of the 
        original task list that you wish to stay in its place.
        
        -- task_list_regenerated  = task_regenerator(task_list_original,beginning,ending)
            -- task_list_original = original task list you want to shuffle
            -- beginning = number of tasks from the beginning you want to stay in its place
            -- ending = number of tasks from the end you want to stay in its place
            -- return: regenerated task list 
        """
        if randomize:
            
            i = same_order_beginning
            final_task_list = []
            shuffled_part = []
            length = len(task_list_org)
            
            while i < (length-same_order_ending):
                
                a = task_list_org[i]
                shuffled_part.append(a)
                i = i+1
                
            random.shuffle(shuffled_part)
            
            i = 0
            len2 = len(shuffled_part)
            
            while i < same_order_beginning:
                    
                b = task_list_org[i]
                final_task_list.append(b)
                i = i + 1
            
            i = 0
            while i < len2:
                    
                c = shuffled_part[i]
                final_task_list.append(c)
                i = i + 1 
            
            if same_order_ending > 0:
                
                i = 1 
                while i <= same_order_ending:
                    
                    j = -1*i
                    b = task_list_org[j]
                    final_task_list.append(b)
                    i = i + 1
                
            return final_task_list
        
        else:
            
            return self.org_task_list
        
    def dimension_changer(self,board_dimensions,number_of_holes):
        
        """
        board_dimensions -> this is an array which has the width and length of the test boards
            e.g. [[60, 60],[70, 80],[90, 70]] -> width, height
            Note: x,y = 0,0 is the bottom left corner of the board
        """
        
        slct_boundary   = len(board_dimensions) - 1 # last index no is needed
        board_no        = random.randint(0, slct_boundary)
        chosen_board    = board_dimensions[board_no] # Add this in the task list somehow
        x_boundary      = chosen_board[0]
        y_boundary      = chosen_board[1]
        
        hole_place = []
        i = 1
        
        while i < number_of_holes:
            
            x_hole = random.randint(0, x_boundary)
            y_hole = random.randint(0, y_boundary)
            hole   = x_hole,y_hole
            hole_place.append(hole)
            i = i +1
        
        
        
        
        
    
    