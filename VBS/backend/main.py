import pathlib
import sqlite3
from datetime import date
from functools import wraps
import json

from flask import (
    Flask,
    g,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
    jsonify
)
from werkzeug import security


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'email' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

ROOT_DIR = str(pathlib.Path(__file__).parent.parent.resolve())

app = Flask(__name__, template_folder=f"{ROOT_DIR}/frontend/templates", static_folder=f"{ROOT_DIR}/frontend/static")
app.secret_key = "vbs-7f3a9c82e1b640d5a0f6c93b2e8d147a"
DATABASE = f"{ROOT_DIR}/backend/database.db"

@app.route('/project-image/<path:filename>')
def project_image(filename):
    return send_from_directory('img_project', filename)


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db



@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()


@app.route('/', methods=['GET'])
def index():
    user = None

    if 'email' in session:
        con = get_db()
        con.row_factory = sqlite3.Row

        row = con.execute(
            """
            SELECT
                id, name, username, email, birthdate,
                description, created_at, friends, peoplefollowed,
                totaltime_mnt, programtime_mnt, bestlongesttime_sec
            FROM users
            WHERE email = ?
            """,
            (session['email'],)
        ).fetchone()

        if row:
            birthdate = date.fromisoformat(row['birthdate'])
            today = date.today()

            age = today.year - birthdate.year - (
                (today.month, today.day) < (birthdate.month, birthdate.day)
            )

            projects = con.execute(
                "SELECT id, name, description, created_at FROM projects WHERE owner_id = ?",
                (row['id'],)
            ).fetchall()

            user = {
                "id": row['id'],
                "name": row['name'],
                "username": row['username'],
                "email": row['email'],
                "age": age,
                "birthdate": row['birthdate'],
                "description": row['description'],
                "created_at": row['created_at'],
                "projects": [dict(project) for project in projects],
                "friends": row['friends'],
                "peoplefollowed": row['peoplefollowed'],
                "totaltime_mnt": row['totaltime_mnt'],
                "programtime_mnt": row['programtime_mnt'],
                "bestlongesttime_sec": row['bestlongesttime_sec']
            }

    con = get_db()
    con.row_factory = sqlite3.Row

    top3_rows = con.execute(
        """
        SELECT category, position, title, description, image
        FROM top3
        ORDER BY category, position
        """
    ).fetchall()

    top3 = {1: [], 2: [], 3: []}

    for project in top3_rows:
        category = project["category"]

        if category in top3:
            top3[category].append(dict(project))

    stats = {
        "active_developers": con.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0],

        "completed_projects": con.execute(
            "SELECT COUNT(*) FROM projects"
        ).fetchone()[0],

        "marketplace_apps": 0
    }

    return render_template(
        "index.html",
        logged_in=user is not None,
        user=user,
        top3=top3,
        stats=stats
    )


@app.route('/login', methods=['GET', 'POST'])
def login():
    
    if request.method == 'GET':
        return render_template("login.html")
    elif request.method == 'POST':
        email = request.form['Email'].lower().strip()
        password = request.form['Password']
        if email and password:
            con = get_db()
            password_hased = con.execute("SELECT password FROM users WHERE email = ?", (email,)).fetchone()
            if not password_hased:
                return render_template("login.html", error="Invalid email or password", Email_log=email, Password_log=password)
            if security.check_password_hash(password_hased[0], password):
                session.clear()
                session['email'] = email
                session['username'] = con.execute("SELECT username FROM users WHERE email = ?", (email,)).fetchone()[0]
                return redirect(url_for('index'))
            else:
                return render_template("login.html", error="Invalid email or password", Email_log=email, Password_log=password)
        else:
            return render_template("login.html", error="Please fill in all fields.", Email_log=email, Password_log=password)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template("login.html")
    elif request.method == 'POST':
        print(request.form)
        Name = request.form['name_signup']
        Username = request.form['username_signup'].lower().strip()
        Email = request.form['email_signup'].lower().strip()
        Password = request.form['password_signup']
        Birthdate = request.form['birth_date']
        
        if Name and Username and Email and Password and Birthdate:
            if any(char.isspace() for char in Password):
                return render_template("login.html", error="Password cannot contain whitespace", show_sign_up=True, Name=Name, Username=Username, Email=Email, Birthdate=Birthdate)
            hashed_password = security.generate_password_hash(Password)
            con = get_db()
            user_exists_em = con.execute("SELECT * FROM users WHERE email = ?", (Email,)).fetchone()
            user_exists_us = con.execute("SELECT * FROM users WHERE username = ?", (Username,)).fetchone()
            if user_exists_em or user_exists_us:
                return render_template("login.html", error="User with this email or username already exists." , show_sign_up=True, Name=Name, Username=Username, Email=Email, Birthdate=Birthdate)
            con.execute("INSERT INTO users (name, username, email, password, birthdate) VALUES (?, ?, ?, ?, ?)", (Name, Username, Email, hashed_password, Birthdate))
            con.commit()
            
            session['email'] = Email
            session['username'] = Username
            return redirect(url_for('index'))
        else:
            return render_template("login.html", error="Please fill in all fields.", show_sign_up=True, Name=Name, Username=Username, Email=Email, Birthdate=Birthdate)

@app.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    return render_template("dashboard.html")

@app.route('/logout', methods=['GET'])
@login_required
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/mipage', methods=['GET'])
@login_required
def mipage():
    return send_from_directory(f"{ROOT_DIR}/frontend/my", "mipage.html")


###################################
#      EXPERIMENTAL PARSER        #
###################################


#FOR THE FRONTEND DEVS: FUNCTIONS SHOULD ALWAYS GO BEFORE OTHER BLOCKS IN project.json.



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

multiinput_block_master_key = {
    "string" : "'{}'",
    "var" : "{}",
    "literal" : "{}",
    "block" : {}
}

def parse_sum_python(block, code):
    types = block["inputs"]["type"].split(":")
    values = block["inputs"]["value"]
    parsed_sum = ""
    i = 0
    for value in values:
        
        if "block" not in value:
            template = multiinput_block_master_key.get(types[i])
            value = template.format(value)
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
            template =f"{multiinput_block_master_key.get(types[i])}, " if i != number -1 else f"{multiinput_block_master_key.get(types[i])}"
            parsed += template.format(stuff)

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




#This is the master key function, add conditions to add a new block
def parse_dispacher_python(block, code):
    blocktype = block["type"]
    x = None
    if blocktype == "call":
        x = parse_call_python(block, code)

    elif blocktype == "multiinputblock":
        x = parse_multiinputblock_python(block, code)

    elif blocktype == "definition":
        x = parse_definition_python(block, code)

    elif blocktype == "return":
        x = parse_return_python(block, code)

    elif blocktype == "sum":
        x = parse_sum_python(block, code)

    elif blocktype == "var":
        x = parse_var_python(block, code)
    
    return x
   
    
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
    
#FOR THE FRONTEND DEVS: FUNCTIONS SHOULD ALWAYS GO BEFORE OTHER BLOCKS IN project.json.

@app.route("/api/python_parser", methods = ["POST"])
def general_parser_python():
    #with open(f"{ROOT_DIR}/backend/project.json", "r") as r:
     #   code = json.load(r)
    data = request.get_json()
    code = data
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
    return  jsonify({"code" : parsed_code}, 200)
        
 #FOR THE FRONTEND DEVS: FUNCTIONS SHOULD ALWAYS GO BEFORE OTHER BLOCKS IN project.json.
   



app.run(debug=True)