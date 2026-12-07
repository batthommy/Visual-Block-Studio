from flask import jsonify
#THIS SCRIPT IS UNCALLED AND CAN BE SAFELY DELETED.
def find_block(block_id, blocks):
    for block in blocks:
        if block == block_id:
            return blocks[block]
        else:
            found = find_block(block_id, blocks[block]["children"])
            if found :
                return found
    return ""

def parse_return_python(block, code):
    values = block["inputs"]["value"]
    parsed_args = ""
    for value in values:
        if "block" in value:
            other_block = find_block(value, code["blocks"])
            parsed_args += parse_dispacher_python(other_block, code)
        else:    
            parsed_args += value
    return f"return {parsed_args}"

def parse_call_python(block, code):
    func_name_raw = block["inputs"]["type"]
    func_name = func_name_raw.split("?")[1]
    args = block["inputs"]["value"]
    parsed_call = ""
    parsed_args = []
    if args:
        for arg in args:
            if "block" in arg:
                other_block = code["blocks"][arg]
                parsed_block = parse_dispacher_python(other_block, code)
                parsed_args.append(parsed_block)
            else:
                parsed_args.append(arg)
        parsed_call = f"{func_name}({", ".join(parsed_args)})"
    else:
        parsed_call = f"{func_name}()\n"
    return parsed_call



def parse_sum_python(block, code):
    types = block["inputs"]["type"].split(":")
    values = block["inputs"]["value"]
    parsed_sum = ""
    i = 0
    for value in values:
        
        if "block" not in value:
            
            parsed_sum += f"{value} " if i == 0 else f"+ {value}"

        else:
            
            other_block = find_block(value, code["blocks"])
            parsed_block = parse_dispacher_python(other_block, code)
            parsed_sum += f"{parsed_block} " if i == 0 else f"+ {parsed_block}"
        i += 1
    return parsed_sum

def parse_multiinputblock_python(block, code):
    types = block["inputs"]["type"].split(":")
    values = block["inputs"]["value"]
    i = 0
    number = len(types)
    parsed = ""
    for stuff in values:
        if "block" not in stuff:
            parsed_stuff =f"{stuff}, " if i != number -1 else f"{stuff}"
            parsed += parsed_stuff

        else:
            other_block= code["blocks"][stuff]
            parsed += parse_dispacher_python(other_block, code)    
        i += 1

    return parsed


def parse_definition_python(block, code):
    func_name = block["inputs"]["value"][0]
    func_args = code["definitions"][func_name]["required_vars"]
    parsed_func = ""
    if func_args:     
        parsed_func += f"def {func_name}({', '.join(func_args)}):\n"

    else:
        parsed_func = f"def {func_name}():\n"
    
    children = block["children"]
    if children:
        visited = set()
        block_id = next(iter(block["children"]))
        while block_id:
            if block_id in visited:
                break
            temp = parse_dispacher_python(children[block_id], code)
            parsed_func += f"    {temp}\n"
            visited.add(block_id)
            block_id = children[block_id]["next"]
        return parsed_func
    else:
        parsed_func += "    pass\n"
    return parsed_func



def parse_var_python(block, code):
    value = block["inputs"]["value"]
    varname = value[0]
    dtype = block["inputs"]["type"]
    if dtype != "block":
        i = 0
        number = len(value)
        parsed_var = f"{varname} = "
        for stuff in value:
            if i == 0:
                i += 1
            else:
                if i != number -1:
                    parsed_var += f"{stuff}, "
                else:
                    parsed_var += f"{stuff}"
        return parsed_var
    else:
        block_id = value[1]
        other_block = code["blocks"][block_id]
        parsed_block = parse_dispacher_python(other_block, code)
        var = f"{varname} = {parsed_block}\n"
        return var


def parse_print_python(block, code):
    value = block["inputs"]["value"]
    parsed_values = []
    for val in value:
        if "block" in val:
            other_block = find_block(val, code["blocks"])
            parsed_block = parse_dispacher_python(other_block, code)
            parsed_values.append(parsed_block)
        else:
            parsed_values.append(val)
    return f"print({', '.join(parsed_values)})"
    


master_key = {
    "call" : parse_call_python,
    "multiinputblock" : parse_multiinputblock_python,
    "definition" : parse_definition_python,
    "return" : parse_return_python,
    "sum" : parse_sum_python,
    "var": parse_var_python,
    "print": parse_print_python
}

#This is the master key function, add conditions to add a new block
def parse_dispacher_python(block, code):
    blocktype = block["type"]
    x = master_key[blocktype]
    block = x(block, code)
    return block if block else "Unknown Block"


def general_parser_python(code):
    #with open(f"{ROOT_DIR}/backend/project.json", "r") as r:
     #   code = json.load(r)
    
    blocks = code["blocks"]
    parsed_code = ""
    scripts = code["scripts"]
    definitions = code["definitions"]
    for definition in definitions:
        defblock = definitions[definition]["defblock"]
        parsed_definition = parse_dispacher_python(code["blocks"][defblock], code)
        parsed_code += parsed_definition
        
    for script in scripts:
        block_id = scripts[script]["first-block"]
        visited = set()
        while block_id:
            if block_id in visited:
                break
            temp = parse_dispacher_python(blocks[block_id], code)
            parsed_code += temp
            visited.add(block_id)
            block_id = blocks[block_id]["next"]
    return parsed_code # jsonify({"code" : parsed_code}, 200)