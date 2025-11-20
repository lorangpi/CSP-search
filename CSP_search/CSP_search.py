# imports and setup
import argparse
from node_class import TreeNode, Variable
from utils import *


import copy

def AC_3(csp):
    '''Arc consistency function
       
       Args
       ----
       csp: dict - includes the list on constraints and the dict of variables in the problem.
       
       Returns
       -------
       bool: whether there is a early failure detection.
    '''
    variables = csp["variables"]
    queue = csp["constraints"].copy()
    while queue:
        Xi, Xj = queue.pop()
        if revise(csp, Xi, Xj):
            if variables[Xi[0]].domain == None:
                return False
            elif len(variables[Xi[0]].domain) == 0:
                return False
            for Xk in neighbors(csp, Xi, Xj):
                queue.append((Xk, Xi))
    return True

def revise(csp, Xi, Xj):
    '''Whether the variable domain has been revised.
       
       Args
       ----
       csp: dict - includes the list on constraints and the dict of variables in the problem.
       Xi: tuple -(variable name1, location of the constraint in the word1)
	   Xj: tuple - (variable name2, location of the constraint in the word2)
       
       Returns
       -------
       bool: has the variable been revised?
    '''
    variables = csp["variables"]
    revised = False
    
    var_i = copy.deepcopy(variables[Xi[0]])
    var_j = copy.deepcopy(variables[Xj[0]])
    if var_i.domain != None:
        for value_i in var_i.domain:
            consistent_flag = False
            var_i.assign_value(value_i)
            for value_j in var_j.domain:
                var_j.assign_value(value_j)
                if var_i.cells[Xi[1]] == var_j.cells[Xj[1]]:
                    consistent_flag = True
            if not(consistent_flag):
                variables[Xi[0]].domain.remove(value_i)
                revised = True
    csp["variables"] = variables
    return revised

def neighbors(csp, Xi, Xj):
    '''returns the neighbors of Xi excluding Xj.
       
       Args
       ----
       csp: dict - includes the list on constraints and the dict of variables in the problem.
       Xi: tuple -(variable name1, location of the constraint in the word1)
	   Xj: tuple - (variable name2, location of the constraint in the word2)
       
       Returns
       -------
       neighbors: list - the neighbors of Xi excluding Xj.
    '''
    neighbors = []
    for constraint in csp["constraints"].copy():
        if constraint[0] == Xi and constraint[1] not in neighbors:
            neighbors.append(constraint[1])
        elif constraint[1] == Xi and constraint[0] not in neighbors:
            neighbors.append(constraint[0])
    while Xj in neighbors:  
        neighbors.remove(Xj)
    return neighbors

def backtrack(node, counter):
    '''The main CSP algorithm.
       
       Args
       ----
       node: TreeNode: an instance of the node in the search.
	   counter: a simple counter for recursive calls to search.
       
       Returns
       -------
       bool: CSP has a solution? if so returns solution
	   counter: int - a simple counter for recursive calls to search.

    '''
    counter += 1
    csp = node.csp.copy()
    assignment = node.assignment.copy()
    
    if check(csp,assignment):
        return assignment, counter
    var = select_unassigned_variable(csp,assignment)
    #values_list = [x.value for x in assignment.values()]
    names_list = [x.name for x in assignment.values()]
    for value in var.domain:
        #if value not in values_list:
        var.assign_value(value)
        if consistent(csp,var,assignment):
            assignment.update({var.name:var})
            csp = update(csp,var,assignment)
            child = TreeNode(csp=csp, assignment=assignment, parent=node)
            result, counter = backtrack(child,counter)
            if result != False:
                return result, counter
            csp = node.csp.copy()
            assignment = node.assignment.copy()
    return False, counter
    
def backtracking_search(csp):
    return backtrack(TreeNode(csp=csp, assignment={}), 0)


if __name__ == "__main__":
	"""
	main checks if two files are given in the parser.

	:param None
	:arg "grid", Read a grid file as input.
	:arg"dictionary", Read a dictionary file as input.
	:arg"preprocess", Preprocess data if not None.
	:return: None. Displays the results and saves a file out of it.
	""" 
	# Initialize parser
	parser = argparse.ArgumentParser()
	# Adding optional argument
	parser.add_argument("grid", help = "Read a grid file as input.")
	parser.add_argument("dictionary", help = "Read a dictionary file as input.")
	parser.add_argument("preprocess", help = "Preprocess data if not None.", nargs='*')
	# Read arguments from command line
	args = parser.parse_args()

	# File mode (file given as arg)
	if args.grid == None:
		print("\nYou must specify a grid file available in the inputData folder")
	elif args.dictionary == None:
		print("\nYou must specify a dictionary file available in the inputData folder")
	else:
		if len(args.preprocess) == 0:
			print("\nNo preprocessing")
			preprocess_flag = False
		else:
			preprocess_flag = True
			print("\nArc Consistency preprocessing")
		# Reads input data file
		print("Reading grid and dictionary data...")
		grid, dictionary_df = load_data(args.grid, args.dictionary)

		variables = dict()
		for i in range(len(grid)):
			for j in range(len(grid[0])):
				name = None
				if grid[i][j].isnumeric():
					across_word = (j==0)
					down_word = (i==0)
					if not(across_word) and grid[i][j-1] == "X":
							across_word = True
					if not(down_word) and grid[i-1][j] == "X":
							down_word = True
					if across_word:
						name = grid[i][j] + "-across"
						#length, constraints_word = find_length_constraints(grid, i, j, "across")
						length = find_length(grid, i, j, "across")
						domain = find_domain(dictionary_df, length)
						var = Variable(name, "across", (i,j), length, domain)
						variables.update({name: var})
					if down_word:
						name = grid[i][j] + "-down"
						#length, constraints_word = find_length_constraints(grid, i, j, "down")
						length = find_length(grid, i, j, "down")
						domain = find_domain(dictionary_df, length)
						var = Variable(name, "down", (i,j), length, domain)
						variables.update({name: var})
		constraints = find_constraints(grid, variables)
		print("Done\n")

		print(len(dictionary_df.word), "words")
		print(len(constraints), "constraints")
		csp = {"variables": variables, "constraints":constraints}
		print("\nInitial assignment and domain sizes:")
		for key in variables:
			print(variables[key])
		if preprocess_flag:
			print("\nDoing arc-consistency pre-processing...\n")
			AC_3(csp)
			print("\nInitial assignment with pre-processed domain sizes:")
			csp["variables"] = variables
			for key in variables:
				print(variables[key])
		solution = backtracking_search(csp)
		print("\n")
		if solution[0] != False:
			print("SUCCESS! Solution found after %d recursive calls to search.\n" %solution[1])
			printSolution_grid(grid,solution[0])
		else:
			print("FAIL: No solution found after %d recursive calls to search.\n" %solution[1])