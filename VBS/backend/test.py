import ast
import json
def serialize(node):
    return {
        "type": type(node).__name__,
        **dict(ast.iter_fields(node))
        }

def deserialize(data):
    if isinstance(data, dict):
        cls = getattr(ast, data.get("type"), None)
        if cls:
            fields = {}
            for key, value in data.items():
                if key != "type":
                    fields[key] = deserialize(value)
            return cls(**fields)
    elif isinstance(data, list):
        return [deserialize(item) for item in data]
    else:
        return data

print("SERIALIZE TEST")
value = '''
def add(a, b):
    return a + b
print(add(3, 5))
'''
x = json.dumps(ast.parse(value), default=serialize, indent=4)
print(x)
print("DESERIALIZE TEST")
unserialized = ast.fix_missing_locations(deserialize(json.loads(x)))
print(ast.unparse(unserialized))