# Imports
from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)  # Name for our Flask application

app.config["SQLALCHEMY_DATABASE_URI"] = 'sqlite:///database.db'
db = SQLAlchemy(app)

# DataClass ~ Row of data
class MyTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(100), nullable=False)
    complete = db.Column(db.Integer, default=0)
    created = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"Task {self.id}"

@app.route("/", methods=['POST', 'GET'])
def index():
    # Add Task
    if request.method == 'POST':
        currentTask = request.form.get('content')  # Safe access
        if not currentTask:
            return "Task content is required!", 400
        
        newTask = MyTask(content=currentTask)
        try:
            db.session.add(newTask)
            db.session.commit()
            return redirect("/")
        
        except Exception as e:
            print(f"Error: {e}")
            return f"Error: {e}", 500
    
    # See all current tasks
    else:
        tasks = MyTask.query.order_by(MyTask.created).all()
        return render_template("index.html", tasks=tasks)

# New Delete Route
@app.route('/delete/<int:id>')
def delete(id):
    task_to_delete = MyTask.query.get_or_404(id)
    try:
        db.session.delete(task_to_delete)
        db.session.commit()
        return redirect("/")
    except Exception as e:
        return f"Error deleting task: {e}", 500

# New Update Route
@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    task = MyTask.query.get_or_404(id)
    if request.method == 'POST':
        task.content = request.form.get('content')
        try:
            db.session.commit()
            return redirect("/")
        except Exception as e:
            return f"Error updating task: {e}", 500
    else:
        return render_template('update.html', task=task)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    
    app.run(debug=False)
