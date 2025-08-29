import ast


class FunctionsService:
    def validate_code_has_handler(self, code: str):
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if not isinstance(node, ast.FunctionDef) or node.name != "handler":
                    continue

                args = node.args.args
                if len(args) == 1 and args[0].arg == "event":
                    return True

                return False
            return False
        except SyntaxError:
            return False
