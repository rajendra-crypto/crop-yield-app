from flask import Flask, render_template, request, redirect, session
import pickle
import numpy as np
from collections import defaultdict

# Database functions
from database.db import (
    init_db,
    insert_data,
    fetch_all,
    create_users_table,
    register_user,
    login_user
)

app = Flask(__name__)
app.secret_key = "secret123"

# Initialize DB
init_db()
create_users_table()

# Load ML model
model = pickle.load(open('model/model.pkl', 'rb'))

# Mapping
crop_map = {"Rice": 0, "Wheat": 1, "Maize": 2}
soil_map = {"Clay": 0, "Loamy": 1, "Sandy": 2}


# ===================== HOME =====================
@app.route('/')
def home():
    if 'user' not in session:
        return redirect('/login')
    return render_template('index.html')


# ===================== REGISTER =====================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        register_user(username, password)
        return redirect('/login')

    return render_template('register.html')


# ===================== LOGIN =====================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = login_user(
            request.form['username'],
            request.form['password']
        )

        if user:
            session['user'] = user[1]
            return redirect('/')
        else:
            return "❌ Invalid credentials"

    return render_template('login.html')


# ===================== LOGOUT =====================
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')


# ===================== PREDICT =====================
@app.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session:
        return redirect('/login')

    try:
        crop = request.form['crop']
        temperature = float(request.form['temperature'])
        rainfall = float(request.form['rainfall'])
        soil = request.form['soil']
        area = float(request.form['area'])

        crop_val = crop_map.get(crop, 0)
        soil_val = soil_map.get(soil, 0)

        features = np.array([[crop_val, temperature, rainfall, soil_val, area]])

        prediction = model.predict(features)
        result = round(prediction[0], 2)

        # Save to DB
        insert_data(crop, temperature, rainfall, soil, area, result)

        return render_template('result.html', result=result)

    except Exception as e:
        return f"Error: {str(e)}"


# ===================== DASHBOARD =====================
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')

    data = fetch_all()

    # Default empty values (VERY IMPORTANT)
    crops = []
    yields = []
    ids = []
    crop_labels = []
    avg_yields = []

    if data:
        crops = [row[1] for row in data]
        yields = [row[6] for row in data]
        ids = [row[0] for row in data]

        # Crop-wise average
        crop_map_data = defaultdict(list)

        for row in data:
            crop_map_data[row[1]].append(row[6])

        for crop, values in crop_map_data.items():
            crop_labels.append(crop)
            avg_yields.append(sum(values) / len(values))

    return render_template(
        'dashboard.html',
        data=data,
        crops=crops,
        yields=yields,
        crop_labels=crop_labels,
        avg_yields=avg_yields,
        ids=ids
    )


# ===================== RUN =====================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)