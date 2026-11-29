import requests

data = {
    "project-info": 
        {
            "title": "Project Title",
            "description": "Project Description",
            "owner_id": 0,
            "team_ids": [0,0,0,0],
            "created_at": "creation date",
            "last_updated": "last update date",
            "status": "Project Status",
            "category": "Project Category",
            "language": "Programming Language"
        },
    "scripts" : {
        "script-1" : {
            "first-block" : "block-1"
        }
    },
    "blocks": {
        "block-1": {
            "type": "var",
            "inputs": {
                "type" : "block",
                "value" : ["x", "block-2"]
            },
            "x" : 12,
            "y" : 12,
            "children" : {},
            "next" : ""
        },

        "block-2": {
            "type": "call",
            "inputs": {
                "type" : "call?hello_world",
                "value" : ["block-3"]
            },
            "x" : None,
            "y" : None,
            "children" : {},
            "next" : ""
        },        
        "block-3": {
            "type": "multiinputblock",
            "inputs": {
                "type" : "string:string",
                "value" : ["jhon", ", Welcome"]
            },
            "x" : None,
            "y" : None,
            "children" : {},
            "next" : ""
        },

        "block-4":{
            "type": "definition",
            "inputs" : {
                "type" : "string",
                "value" : ["hello_world"]
            },
            "x" : 54,
            "y" : 22,
            "children" : {
                "block-5": {
                    "type": "return",
                    "inputs": {
                        "type" : "block",
                        "value" : ["block-6"]
                    },
                    "x" : None,
                    "y" : None,
                    "children" : {},
                    "next" : ""
                },
                "block-6" : {
                    "type" : "sum",
                    "inputs" : {
                        "type": "var:block",
                        "value": ["name", "block-7"]
                    },
                    "x": None,
                    "y": None,
                    "children" : {},
                    "next": ""
                },
                "block-7" : {
                    "type" : "sum",
                    "inputs" : {
                        "type": "var:string",
                        "value": ["message", "test"]
                    },
                    "x": None,
                    "y": None,
                    "children" : {},
                    "next": ""
                }
                        
            },
            "next" : ""            
        }

    },
    "definitions" : {
        "hello_world" : {
            "type": "function",
            "defblock": "block-4",
            "required_vars": {"name" : "", "message" : "str"}
        }
    }
}
#yeah ik that hardcoding this isn't good, but i'm lazy -Ilsecco
r = requests.post('http://127.0.0.1:5000/api/python_parser', json=data)
print(r.text)