import ast
import json
from utilities import python_utils

print("SERIALIZE TEST")
value = '''
def add(a, b):
    return a + b
print(add(3, 5))
'''
x = json.dumps(ast.parse(value), default=python_utils.serialize_pythonAST, indent=4)
print(x)
print("DESERIALIZE TEST")
unserialized = ast.fix_missing_locations(python_utils.deserialize_pythonAST(json.loads(x)))
print(ast.unparse(unserialized))