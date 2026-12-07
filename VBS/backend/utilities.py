import ast
import typing, types
class python_utils:
    def serialize_pythonAST(node):

        if isinstance(node, bytes):
            return {
                "_type": "__bytes__",
                "value": list(node)
            }

        if isinstance(node, complex):
            return {
                "_type": "__complex__",
                "real": node.real,
                "imag": node.imag
            }

        if node is Ellipsis:
            return {
                "_type": "__ellipsis__"
            }

        return {
            "_type": type(node).__name__,
            **dict(ast.iter_fields(node))
            }

    def deserialize_pythonAST(data):
        if isinstance(data, dict):


            if data["_type"] == "__bytes__":
                return bytes(data["value"])

            if data["_type"] == "__complex__":
                return complex(data["real"], data["imag"])

            if data["_type"] == "__ellipsis__":
                return Ellipsis

            cls = getattr(ast, data.get("_type"), None)
            if cls:
                fields = {}
                for key, value in data.items():
                    if key != "_type":
                        fields[key] = python_utils.deserialize_pythonAST(value)
                return cls(**fields)
        elif isinstance(data, list):
            return [python_utils.deserialize_pythonAST(item) for item in data]
        else:
            return data

    def catalogue():
        catalogue = {}
        for name, cls in vars(ast).items():
            if not isinstance(cls, type)  :
                continue
            if not issubclass(cls, ast.AST):
                continue
            if "_field_types" not in cls.__dict__:
                continue
            catalogue[name] = {
                "category": cls.__base__.__name__,
                "fields": {key: str(value) for key, value in cls._field_types.items()}
            }
        return catalogue


'''{      

    "type": "BinOp",
    "fields": {
        "op": "Add"
    },    

    "inputs": {
        "left": {
            "block": {
                "type": "Constant",
                "fields": {
                    "value": 5
                }
            }
        },
        "right": {
            "block": {
                "type": "Constant",
                "fields": {
                    "value": 3
                }
            }
        }
    }
}'''