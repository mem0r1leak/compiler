class BoundNode:
    def __init__(self, variable, value):
        self.variable = variable
        self.value = value


def reduce_variable_use(ast):
    nodes = []

