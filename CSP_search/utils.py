# imports and setup
import pandas as pd
import heapq

locations_df = None
distances_df = None

def load_data(grid_file, dic_file):
    '''Fetch the data into a panda dataframe dictionary and a list of list grid.
       
       Args
       ----
       grid_file: str - grid file name
       dic_file: str - dictionary file name
       
       Returns
       -------
       dictionary_df: pd.dataframe - the list of available words
       grid: list of list - the array of the input grid
    '''
    grid_name = "./inputData/" + grid_file
    dict_name = "./inputData/" + dic_file

    dictionary = list()
    grid = list()
    file_head = None
    for line in open(dict_name):
        li=line.strip()
        if li.startswith("#"):
            pass
        else:
            line_list = line.rstrip().split(" ")
            dictionary.append(line_list)
    for line in open(grid_name):
        li=line.strip()
        if li.startswith("#"):
            pass
        else:
            line_list = line.rstrip().replace("  "," ").split(" ")
            if line_list[0] == "":
                line_list = line_list[1:]
            grid.append(line_list)      

    dictionary_df = pd.DataFrame(dictionary, columns=['word'])
    grid = grid[1:]

    return grid, dictionary_df


def find_constraints(grid, variables):
    '''Builds a list of constraints given by tuples of the variable name and the location (in the word) of the intersection with the other word.
       
       Args
       ----
       grid: list of list - the input grid
       variables: dict - dictionary of each variable instance
       
       Returns
       -------
       constraints: list of list of two tuples: [(variable name1, location of the constraint in the word1),(variable name2, location of the constraint in the word2)]
    '''
    constraints = list()
    for var in variables:
        if variables[var].direction == "across":
            line, column = variables[var].location
            length = variables[var].length
            for j in range(column, column+length):
                if grid[line][j] != "X":
                    if line >0 and grid[line-1][j] != "X" or grid[line][j].isnumeric():
                        i = line +1
                        word_intersection = False
                        while not(word_intersection):
                            i -= 1
                            if grid[i][j].isnumeric() and (grid[i][j] + "-down") in variables.keys():
                                word_intersection = True 
                        line_second_var, _ = variables[grid[i][j] + "-down"].location
                        constraints.append([(variables[var].name,str(j-column)),(variables[grid[i][j] + "-down"].name,str(line-line_second_var))])
                        variables[var].constraining += 1
                        variables[grid[i][j] + "-down"].constraining += 1
    return constraints


def find_length(grid, line, column, direction):
    '''Finds the length of the variable.
       
       Args
       ----
       grid: list of list - input grid
       line: int - horizontal index of the variable start location in the grid
       column: int - vertical index of the variable start location in the grid
       direction: str - across or down
       
       Returns
       -------
       length: int - lenght of the variable in the grid.
    '''
    length = 0
    if direction == "across":
        for j in range(column, len(grid[0])):
            if grid[line][j] != "X":
                length += 1                                 
    elif direction == "down":
        for i in range(line, len(grid)):
            if grid[i][column] != "X":
                length += 1
    return length


def find_domain(dictio_df, length):
    '''I.e. finds the set of words in the dictionary whose lenghts match the variable length. 
       
       Args
       ----
       dictio_df: panda df - the dataframe of all words in the dict
       length: str - the lenght of the variable
       
       Returns
       -------
       list: list - the list of all words whose lenghts match the variable length. 
    '''
    return dictio_df["word"][dictio_df["word"].where(dictio_df["word"].str.len()==length).notna()].tolist()

def check(csp,assignment):
    '''Checks if the assignment has been completed
       
       Args
       ----
       csp: dict - includes the list on constraints and the dict of variables in the problem.
       assignement: list - list of all variables that have already been assigned a value.
       
       Returns
       -------
       is_complete: bool- whether the assignment is complete.
    '''
    is_complete = False
    if len(assignment.keys()) == len(csp["variables"].keys()):
        is_complete = True
        for constraint in csp["constraints"]:
            if not(assignment[constraint[0][0]].cells[str(constraint[0][1])] == assignment[constraint[1][0]].cells[str(constraint[1][1])]):
               is_complete = False 
    return is_complete

def select_unassigned_variable(csp,assignment):
    '''Selection strategy, defined with headq selecting the Most Constrained Variable and breaking ties with Most Constraining Variable
       
       Args
       ----
       csp: dict - includes the list on constraints and the dict of variables in the problem.
       assignement: list - list of all variables that have already been assigned a value.
       
       Returns
       -------
       var: Variable - the chosen variable to assign a value next
    '''
    available_vars = [i for i in csp["variables"].values() if i not in assignment.values()]
    #heapq.heapify(available_vars)
    var = heapq.heappop(available_vars)
    return var

def update(csp,added_var,assignment):
    '''Updates the constraining info of each variable and their associate domain while assigning a value to one variable.
       
       Args
       ----
       csp: dict - includes the list on constraints and the dict of variables in the problem.
       added_var: Variable - the variable which was previouxly assigned a value.
       assignement: list - list of all variables that have already been assigned a value.
       
       Returns
       -------
       csp: dict - with its Variable instances info updates.
    '''
    for var in csp["variables"].values():
        if var not in assignment.values():
            for constraint in csp["constraints"]:
                if var.name == constraint[0][0] and added_var == constraint[1][0]:
                    print(added_var.value)
                    if added_var.value in var.domain:
                        print(var.domain)
                        var.domain.remove(value)
                        print(var.domain)
                        print("")
                    var.constraining -= 1
                    csp["variables"][var.name] = var
                elif var.name == constraint[1][0] and added_var == constraint[0][0]:
                    print(added_var.value)
                    if added_var.value in var.domain:
                        print(var.domain)
                        var.domain.remove(value)
                        print(var.domain)
                        print("")
                    var.constraining -= 1
                    csp["variables"][var.name] = var
    return csp

def consistent(csp,var,assignment):
    '''Checks if a value assignment is consistent with the constraints.
       
       Args
       ----
       csp: dict - includes the list on constraints and the dict of variables in the problem.
       added_var: Variable - the variable being studied (including the info of the chosen value)
       assignement: list - list of all variables that have already been assigned a value.
       
       Returns
       -------
       is_consistent: bool- whether the value choice is consistent.
    '''
    is_consistent = True
    for constraint in csp["constraints"]:
        if var.name == constraint[0][0] and constraint[1][0] in assignment: 
            if not(var.cells[str(constraint[0][1])] == assignment[constraint[1][0]].cells[str(constraint[1][1])]):
               is_consistent = False     
            #except:
            #    is_consistent = False  
        elif var.name == constraint[1][0] and constraint[0][0] in assignment:

            if not(assignment[constraint[0][0]].cells[str(constraint[0][1])] == var.cells[str(constraint[1][1])]):
               is_consistent = False 
            #except:
            #    is_consistent = False  
    return is_consistent

def printSolution_lines(solution):
    '''Prints out solution line by line
       
       Args
       ----
       solution: the dict of the final assignements of all variables
    ''' 
    if solution == False:
        return
    for key in solution:
        print(key, solution[key].value)

def printSolution_grid(grid, solution):
    '''Prints out solution in form of a grid.
       
       Args
       ----
       solution: the dict of the final assignements of all variables
    ''' 
    if solution == False:
        return
    grid_result = grid
    for key in solution.keys():
        var = solution[key]
        line, column = var.location
        if var.direction == "across":
            for j in range(column, len(grid[0])):
                grid_result[line][j] = var.cells[str(j-column)]
        elif var.direction == "down":
            for i in range(line, len(grid)):
                grid_result[i][column] = var.cells[str(i-line)]
    for line in grid_result:
        print(''.join(line).replace("X"," "))