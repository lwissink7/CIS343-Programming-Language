class Binary:
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right


class Unary:
    def __init__(self, operator, right):
        self.operator = operator
        self.right = right


class Grouping:
    def __init__(self, expression):
        self.expression = expression


class Literal:
    def __init__(self, value):
        self.value = value


class Variable:
    def __init__(self, name):
        self.name = name


class Assign:
    def __init__(self, name, value):
        self.name = name
        self.value = value


class PrintStmt:
    def __init__(self, expression):
        self.expression = expression


class ExprStmt:
    def __init__(self, expression):
        self.expression = expression


class VarStmt:
    def __init__(self, name, initializer):
        self.name = name
        self.initializer = initializer


class BlockStmt:
    def __init__(self, statements):
        self.statements = statements


class IfStmt:
    def __init__(self, condition, then_branch, else_branch):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch


class WhileStmt:
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body


class Logical:
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right
