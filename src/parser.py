from ast_nodes import Binary, Unary, Grouping, Literal, Variable, Assign, PrintStmt, ExprStmt, VarStmt, BlockStmt, IfStmt, WhileStmt, Logical


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.had_error = False

    def parse(self):
        statements = []

        while not self.is_end():
            item = self.declaration()
            if item is not None:
                statements.append(item)

        return statements

    def declaration(self):
        try:
            if self.match(["VAR"]):
                return self.var_declaration()
            return self.statement()
        except ParseError:
            self.synchronize()
            return None

    def var_declaration(self):
        name = self.consume("IDENTIFIER", "Expected variable name.")
        value = None

        if self.match(["EQUAL"]):
            value = self.expression()

        self.consume("SEMICOLON", "Expected ';' after variable declaration.")
        return VarStmt(name, value)

    def statement(self):
        if self.match(["IF"]):
            return self.if_statement()

        if self.match(["WHILE"]):
            return self.while_statement()

        if self.match(["FOR"]):
            return self.for_statement()

        if self.match(["PRINT"]):
            expr = self.expression()
            self.consume("SEMICOLON", "Expected ';' after print statement.")
            return PrintStmt(expr)

        if self.match(["LEFT_BRACE"]):
            return BlockStmt(self.block())

        if self.match(["RIGHT_BRACE"]):
            self.error(self.previous(), "Unexpected '}' without matching '{'.")

        expr = self.expression()
        self.consume("SEMICOLON", "Expected ';' after expression.")
        return ExprStmt(expr)

    def if_statement(self):
        self.consume("LEFT_PAREN", "Expected '(' after if.")
        condition = self.expression()
        self.consume("RIGHT_PAREN", "Expected ')' after if condition.")

        if self.check("VAR"):
            self.error(self.peek(), "Use braces around variable declaration in if body.")

        then_branch = self.statement()
        else_branch = None

        if self.match(["ELSE"]):
            else_branch = self.statement()

        return IfStmt(condition, then_branch, else_branch)

    def while_statement(self):
        self.consume("LEFT_PAREN", "Expected '(' after while.")
        condition = self.expression()
        self.consume("RIGHT_PAREN", "Expected ')' after while condition.")
        body = self.statement()
        return WhileStmt(condition, body)

    def for_statement(self):
        self.consume("LEFT_PAREN", "Expected '(' after for.")

        initializer = None
        if self.match(["SEMICOLON"]):
            pass
        elif self.match(["VAR"]):
            initializer = self.var_declaration()
        else:
            initializer = self.expression()
            self.consume("SEMICOLON", "Expected ';' after for initializer.")
            initializer = ExprStmt(initializer)

        condition = None
        if not self.check("SEMICOLON"):
            condition = self.expression()
        self.consume("SEMICOLON", "Expected ';' after for condition.")

        increment = None
        if not self.check("RIGHT_PAREN"):
            increment = self.expression()
        self.consume("RIGHT_PAREN", "Expected ')' after for clauses.")

        body = self.statement()

        if increment is not None:
            body = BlockStmt([body, ExprStmt(increment)])

        if condition is None:
            condition = Literal(True)
        body = WhileStmt(condition, body)

        if initializer is not None:
            body = BlockStmt([initializer, body])

        return body

    def block(self):
        statements = []

        while not self.check("RIGHT_BRACE") and not self.is_end():
            item = self.declaration()
            if item is not None:
                statements.append(item)

        self.consume("RIGHT_BRACE", "Expected '}' after block.")
        return statements

    def expression(self):
        return self.assignment()

    def assignment(self):
        expr = self.or_expr()

        if self.match(["EQUAL"]):
            equals = self.previous()
            value = self.assignment()

            if isinstance(expr, Variable):
                return Assign(expr.name, value)

            self.error(equals, "Invalid assignment target.")

        return expr

    def or_expr(self):
        expr = self.and_expr()

        while self.match(["OR"]):
            operator = self.previous()
            right = self.and_expr()
            expr = Logical(expr, operator.text, right)

        return expr

    def and_expr(self):
        expr = self.equality()

        while self.match(["AND"]):
            operator = self.previous()
            right = self.equality()
            expr = Logical(expr, operator.text, right)

        return expr

    def equality(self):
        expr = self.comparison()

        while self.match(["BANG_EQUAL", "EQUAL_EQUAL"]):
            operator = self.previous()
            right = self.comparison()
            expr = Binary(expr, operator.text, right)

        return expr

    def comparison(self):
        expr = self.term()

        while self.match(["GREATER", "GREATER_EQUAL", "LESS", "LESS_EQUAL"]):
            operator = self.previous()
            right = self.term()
            expr = Binary(expr, operator.text, right)

        return expr

    def term(self):
        expr = self.factor()

        while self.match(["MINUS", "PLUS"]):
            operator = self.previous()
            right = self.factor()
            expr = Binary(expr, operator.text, right)

        return expr

    def factor(self):
        expr = self.unary()

        while self.match(["SLASH", "STAR"]):
            operator = self.previous()
            right = self.unary()
            expr = Binary(expr, operator.text, right)

        return expr

    def unary(self):
        if self.match(["BANG", "MINUS"]):
            operator = self.previous()
            right = self.unary()
            return Unary(operator.text, right)

        return self.primary()

    def primary(self):
        if self.match(["FALSE"]):
            return Literal(False)

        if self.match(["TRUE"]):
            return Literal(True)

        if self.match(["NIL"]):
            return Literal(None)

        if self.match(["NUMBER", "STRING"]):
            return Literal(self.previous().value)

        if self.match(["IDENTIFIER"]):
            return Variable(self.previous())

        if self.match(["LEFT_PAREN"]):
            expr = self.expression()
            self.consume("RIGHT_PAREN", "Expected ')' after expression.")
            return Grouping(expr)

        if self.is_end():
            self.error(self.peek(), "Expected expression.")
        else:
            self.error(self.peek(), "Unexpected token: " + self.peek().text)

    def consume(self, kind, message):
        if self.match([kind]):
            return self.previous()

        self.error(self.peek(), message)

    def synchronize(self):
        while not self.is_end():
            if self.peek().kind == "SEMICOLON":
                self.advance()
                return

            if self.peek().kind == "RIGHT_BRACE":
                return

            self.advance()

    def match(self, kinds):
        for kind in kinds:
            if self.check(kind):
                self.advance()
                return True

        return False

    def check(self, kind):
        if self.is_end():
            return False

        return self.peek().kind == kind

    def advance(self):
        if not self.is_end():
            self.current += 1

        return self.previous()

    def is_end(self):
        return self.peek().kind == "EOF"

    def peek(self):
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def error(self, token, message):
        print("[line " + str(token.line) + "] Error: " + message)
        self.had_error = True
        raise ParseError()
