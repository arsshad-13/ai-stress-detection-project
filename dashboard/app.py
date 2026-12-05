from flask import Flask, render_template, request, redirect, url_for, flash, session
import subprocess
import threading
import os
import time
import socket

# Dynamically determine the base path (root of your project)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

app.secret_key = 'your_secret_key'  # Replace with a strong key in production

# Dummy credentials
USER_CREDENTIALS = {
    'admin': 'admin123',
    'user': 'password'
}

# Function to check if a port is in use
def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0

# Function to run Streamlit in the background on port 8503
def run_streamlit():
    if not is_port_in_use(8503):
        subprocess.Popen(
            ["streamlit", "run", "dashboard_streamlit.py", "--server.port=8503"],
            cwd=BASE_DIR
        )
        time.sleep(3)  # Give Streamlit time to start

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in USER_CREDENTIALS and USER_CREDENTIALS[username] == password:
            session['user'] = username
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid username or password", "danger")
    return render_template("login.html")

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template("dashboard.html")

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route('/monitor')
def monitor():
    # Start Streamlit if not already running
    threading.Thread(target=run_streamlit).start()
    return redirect("http://localhost:8501")  # Redirect to Streamlit dashboard

@app.route('/video_call')
def video_call():
    return render_template("video_call.html")

if __name__ == '__main__':
    app.run(debug=True)
