# imports and setup
class Variable:
    '''Object for storing variables infos.
    
       Members: 
       --------
        name: str - name of the variable
        direction: str - across or down
        location: tuple of two int - column and row
        length: int
        domain: list - of all words matching the length
        value: the assigned value
           
        Implicits
        ---------
        String conversion: defined based upon state.
        Comparison: lt (<) operator compares for variable selection strategy.
        
        Methods
        -------
        assign_value: assigns a value to the variable
    '''
    def __init__(self, name, direction, location, length, domain, value="NO_VALUE"):
        self.name = name
        self.direction = direction
        self.location = location 
        self.value = value
        self.length = length
        self.domain = domain
        self.constraining = 0
        self.cells = dict()
        for i in range(self.length):
            cell = {str(i): None}
            self.cells.update(cell)
        
    def __lt__(self, next_var):
        if len(self.domain) == len(next_var.domain):
            return self.constraining > next_var.constraining
        return len(self.domain) > len(next_var.domain)
    
    def __str__(self):
        return self.name+" = "+str(self.value)+" (%d values possible)"%(len(self.domain))
    
    def assign_value(self, value):
        self.value = value
        self.cells = {}
        for i in range(self.length):
            cell = {str(i): value[i]}
            self.cells.update(cell)
        return

class TreeNode:
    '''Object for storing search-tree node data of the evolution of the assignments.
    
       Members: 
       --------
       csp: dict - includes the list on constraints and the dict of variables in the problem.
       assignement: list - list of all variables that have already been assigned a value.
       parent: TreeNode that led to this node in search
           Note: will be None if and only if this is starting node
           
        Implicits
        ---------
        String conversion: defined based upon state.
        
    '''
    def __init__(self, csp, assignment, parent=None):
        self.csp = csp
        self.assignment = assignment
        self.parent = parent

    def __str__(self):
        return self.assignment