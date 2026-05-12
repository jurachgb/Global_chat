from flask import Flask,render_template,request,session,redirect
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from helpers import validation_name,validation_email,validation_password
from flask_session import Session

app=Flask(__name__)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

def erro(template,mensagem,**kwargs):
    return render_template(template,erro=mensagem,**kwargs)


@app.route("/")
def home():
    return render_template("home.html")
    
@app.route("/cadastro", methods=["GET","POST"])
def cadastro():
    if request.method=="GET":
        return render_template("cadastro.html")
    else:
        name=request.form.get("user")
        name_error=validation_name(name)
        if name_error:
            return erro("cadastro.html",name_error)

        email=request.form.get("email")
        email_error=validation_email(email)
        db=sqlite3.connect("cadastro.db")
        existing_user=db.execute("SELECT id FROM users WHERE email=?",(email,)).fetchone()
        db.close()
        if existing_user:
            return erro("cadastro.html","Email already registered")
        if email_error:
            return erro("cadastro.html",email_error)
        

        password=request.form.get("password")
        password_error=validation_password(password)
        if password_error:
            return erro("cadastro.html",password_error)
        
        
        repass=request.form.get("repass")
        repass_error=validation_password(repass)
        if repass_error:
            return erro("cadastro.html",repass_error)
        elif repass!=password:
            return erro("cadastro.html","Passwords do not match")

        password_hash=generate_password_hash(password)
        db=sqlite3.connect("cadastro.db")
        db.execute("INSERT INTO users (name,email,password) VALUES (?,?,?)",(name,email,password_hash))
        db.commit()
        db.close()
        return render_template("login.html")



@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    else:
        email = request.form.get("email")
        senha = request.form.get("password")
        
        db = sqlite3.connect("cadastro.db")
        user = db.execute("SELECT id, password FROM users WHERE email=?", (email,)).fetchone()
        db.close()
        
        if user is None or not check_password_hash(user[1], senha):
            return erro("login.html", "Email ou senha inválidos")
        
        session["user_id"] = user[0]
        return redirect("/index")

@app.route("/index")
def index():
    if "user_id" not in session:
        return redirect("/login")
    db = sqlite3.connect("cadastro.db")
    messages = db.execute("SELECT users.name, chat.message, chat.timestamp FROM chat JOIN users ON chat.user_id = users.id ORDER BY chat.timestamp ASC").fetchall()

    user = db.execute("SELECT name FROM users WHERE id=?", (session["user_id"],)).fetchone()
    db.close()
    return render_template("index.html", messages=messages, session_name=user[0])      
    
@app.route("/edit/<int:id>", methods=["GET","POST"])
def edit(id):
    if session.get("user_id") != id:
        return redirect("/index")
    
    if request.method=="GET":
        db=sqlite3.connect("cadastro.db")
        user=db.execute("SELECT name,email FROM users WHERE id=?",(id,)).fetchone()
        db.close()
        if user is None:
            return erro("index.html","User not found")
        return render_template("edit.html",user=user)
    else:
        name=request.form.get("user")
        name_error=validation_name(name)
        if name_error:
            return erro("edit.html",name_error,id=id)

        password=request.form.get("password")
        password_error=validation_password(password)
        if password_error:
            return erro("edit.html",password_error,id=id)
        repass=request.form.get("repass")
        repass_error=validation_password(repass)
        if repass_error:
            return erro("edit.html",repass_error,id=id)
        elif repass!=password:
            return erro("edit.html","Passwords do not match")

        confirmation=request.form.get("confirmation")
        db=sqlite3.connect("cadastro.db")
        user=db.execute("SELECT password FROM users WHERE id=?",(id,)).fetchone()
        db.close()
        
        if not check_password_hash(user[0], confirmation):
            return erro("edit.html","Incorrect password",id=id)
        else:
            password_hash=generate_password_hash(password)
            db=sqlite3.connect("cadastro.db")
            db.execute("UPDATE users SET name=?, password=? WHERE id=?",(name,password_hash,id))
            db.commit()
            db.close()
            return redirect("/index")

@app.route("/delete/<int:id>", methods=["GET","POST"])
def delete(id):
    db=sqlite3.connect("cadastro.db")
    users=db.execute("Select name from users").fetchall()
    if session.get("user_id") != id:
        db.close()
        return redirect("/index")
    
    if request.method=="POST":
        email=request.form.get("email")
        password=request.form.get("password")

        email_error=validation_email(email)
        if email_error:
            db.close()
            return erro("delete.html",email_error)
        password_error=validation_password(password)
        if password_error:
            db.close()
            return erro("delete.html",password_error)

        db.execute("DELETE FROM chat WHERE user_id=?",(id,))
        db.execute("DELETE FROM users WHERE id=?",(id,))
        db.commit()
        db.close()
        session.clear()
        return redirect("/")
    
    db.close()
    return render_template("delete.html",id=id,users=users)

@app.route("/quit")
def quit():
    session.clear()
    return redirect("/")

@app.route("/text/<int:id>", methods=["POST"])
def text(id):
    if "user_id" not in session:
        return redirect("/login")
    
    message = request.form.get("text")
    if not message or message.strip() == "":
        return redirect("/index")
    
    db = sqlite3.connect("cadastro.db")
    name = db.execute("SELECT name FROM users WHERE id=?", (id,)).fetchone()[0]
    db.execute("INSERT INTO chat (user_id, name, message) VALUES (?,?,?)",(id, name, message))
    db.commit()
    db.close()
    return redirect("/index") 


if __name__ == "__main__":
    app.run(debug=True)