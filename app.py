import sqlite3
import os
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder='.', static_url_path='')
DB_FILE_SQLITE = 'wheels.db'

# MySQL Config (XAMPP default settings)
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'wheels_db'
}

USE_MYSQL = False

# Detect if we can connect to XAMPP MySQL
try:
    import mysql.connector
    # Try connecting to MySQL server to check if it's active
    test_conn = mysql.connector.connect(
        host=MYSQL_CONFIG['host'],
        user=MYSQL_CONFIG['user'],
        password=MYSQL_CONFIG['password']
    )
    cursor = test_conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS wheels_db")
    test_conn.commit()
    cursor.close()
    test_conn.close()
    
    USE_MYSQL = True
    print(">>> XAMPP MySQL detected and connected successfully!")
except Exception as e:
    print(f">>> XAMPP MySQL not detected or not active ({e}). Falling back to SQLite local database.")
    USE_MYSQL = False

def get_db_connection():
    if USE_MYSQL:
        import mysql.connector
        return mysql.connector.connect(**MYSQL_CONFIG)
    else:
        conn = sqlite3.connect(DB_FILE_SQLITE)
        conn.row_factory = sqlite3.Row
        return conn

def execute_query(query, args=(), one=False, commit=False):
    """Executes a query and returns dictionaries, supporting both MySQL and SQLite placeholders"""
    conn = get_db_connection()
    
    # Adjust placeholders (? for SQLite, %s for MySQL)
    if USE_MYSQL:
        query_adjusted = query.replace('?', '%s')
        cursor = conn.cursor(dictionary=True)
    else:
        query_adjusted = query
        cursor = conn.cursor()
        
    try:
        cursor.execute(query_adjusted, args)
        
        if commit:
            conn.commit()
            result = cursor.lastrowid
        else:
            rows = cursor.fetchall()
            if USE_MYSQL:
                result = rows
            else:
                result = [dict(row) for row in rows]
                
            if one:
                result = result[0] if result else None
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()
        
    return result

def init_db():
    # Setup tables schema
    queries = [
        # Wheels table
        '''
        CREATE TABLE IF NOT EXISTS wheels (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            category VARCHAR(100),
            image_url VARCHAR(500),
            description TEXT,
            size VARCHAR(100),
            finishes VARCHAR(255),
            price REAL
        )
        ''' if USE_MYSQL else '''
        CREATE TABLE IF NOT EXISTS wheels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            image_url TEXT,
            description TEXT,
            size TEXT,
            finishes TEXT,
            price REAL
        )
        ''',
        
        # Services table
        '''
        CREATE TABLE IF NOT EXISTS services (
            id INT AUTO_INCREMENT PRIMARY KEY,
            icon VARCHAR(50),
            title VARCHAR(255) NOT NULL,
            description TEXT
        )
        ''' if USE_MYSQL else '''
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            icon TEXT,
            title TEXT NOT NULL,
            description TEXT
        )
        ''',
        
        # Contact info table
        '''
        CREATE TABLE IF NOT EXISTS contact_info (
            id INT AUTO_INCREMENT PRIMARY KEY,
            support_email VARCHAR(255),
            office_address TEXT,
            phone VARCHAR(100)
        )
        ''' if USE_MYSQL else '''
        CREATE TABLE IF NOT EXISTS contact_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            support_email TEXT,
            office_address TEXT,
            phone TEXT
        )
        ''',
        
        # Registrations table
        '''
        CREATE TABLE IF NOT EXISTS registrations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            email VARCHAR(255) NOT NULL,
            phone VARCHAR(100) NOT NULL,
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''' if USE_MYSQL else '''
        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        '''
    ]
    
    conn = get_db_connection()
    if USE_MYSQL:
        cursor = conn.cursor(dictionary=True)
    else:
        cursor = conn.cursor()
        
    for q in queries:
        cursor.execute(q)
    conn.commit()
    
    # Seed Wheels if empty
    cursor.execute('SELECT COUNT(*) as count FROM wheels' if USE_MYSQL else 'SELECT COUNT(*) FROM wheels')
    count = cursor.fetchone()
    wheels_count = count['count'] if USE_MYSQL else count[0]
    
    if wheels_count == 0:
        wheels_data = [
            ("GT-F1 Flow Form", "Flow Formed", "https://images.unsplash.com/photo-1549399542-7e3f8b79c341?auto=format&fit=crop&w=600&q=80", "Ultra-lightweight flow-formed performance alloy engineered for sport sedans and track performance.", '19", 20"', "Matte Black, Liquid Bronze", 349.99),
            ("GT-S2 Concave", "Signature Series", "https://images.unsplash.com/photo-1611245053779-e5015b7c0ff7?auto=format&fit=crop&w=600&q=80", "Multi-spoke premium luxury alloy featuring a deep concave profile and hand-brushed finish.", '18", 19", 20"', "Hyper Silver, Satin Black", 389.99),
            ("GT-R5 Monoblock", "Racing Series", "https://images.unsplash.com/photo-1580273916550-e323be2ae537?auto=format&fit=crop&w=600&q=80", "Track-inspired monoblock design offering exceptional brake clearance and high-speed stability.", '19"', "Gloss Gold, Gunmetal Grey", 429.99),
            ("GT-X8 Offroad", "SUV & Truck", "https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?auto=format&fit=crop&w=600&q=80", "Heavy-duty load-rated design tailored for luxury SUVs and adventure vehicles requiring ultimate durability.", '20", 21", 22"', "Satin Graphite, Gloss Black", 499.99)
        ]
        placeholder = '%s, %s, %s, %s, %s, %s, %s' if USE_MYSQL else '?, ?, ?, ?, ?, ?, ?'
        cursor.executemany(f'''
            INSERT INTO wheels (name, category, image_url, description, size, finishes, price)
            VALUES ({placeholder})
        ''', wheels_data)
        conn.commit()

    # Seed Services if empty
    cursor.execute('SELECT COUNT(*) as count FROM services' if USE_MYSQL else 'SELECT COUNT(*) FROM services')
    count = cursor.fetchone()
    services_count = count['count'] if USE_MYSQL else count[0]
    
    if services_count == 0:
        services_data = [
            ("🛠️", "Precision Fitment", "State-of-the-art mounting, high-speed 3D wheel balancing, and custom alignment tailored to your vehicle's specific geometry."),
            ("🎨", "Custom Finishes", "Personalize your alloys with premium durable powder coatings, custom paint matches, and high-gloss clear finishes."),
            ("🏎️", "Chassis Tuning", "Upgrade your vehicle with coilovers, lowering springs, performance brake kits, and spacers designed to optimize your new wheel fitment.")
        ]
        placeholder = '%s, %s, %s' if USE_MYSQL else '?, ?, ?'
        cursor.executemany(f'''
            INSERT INTO services (icon, title, description)
            VALUES ({placeholder})
        ''', services_data)
        conn.commit()

    # Seed Contact Details if empty
    cursor.execute('SELECT COUNT(*) as count FROM contact_info' if USE_MYSQL else 'SELECT COUNT(*) FROM contact_info')
    count = cursor.fetchone()
    contact_count = count['count'] if USE_MYSQL else count[0]
    
    if contact_count == 0:
        placeholder = '%s, %s, %s' if USE_MYSQL else '?, ?, ?'
        cursor.execute(f'''
            INSERT INTO contact_info (support_email, office_address, phone)
            VALUES ({placeholder})
        ''', ("info@gtformwheels.com", "123 Alloys Blvd, Performance District, Wellness City 90210", "+1 (202) 555-0199"))
        conn.commit()

    cursor.close()
    conn.close()

# ----------------- SERVER ROUTES -----------------

@app.route('/')
def home():
    return send_from_directory('.', 'website.html')

@app.route('/style.css')
def style_css():
    return send_from_directory('.', 'style.css')

@app.route('/admin')
def admin():
    return send_from_directory('templates', 'admin.html')

# ----------------- PUBLIC API ENDPOINTS -----------------

@app.route('/api/wheels', methods=['GET'])
def get_wheels():
    try:
        wheels = execute_query('SELECT * FROM wheels')
        return jsonify(wheels), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/services', methods=['GET'])
def get_services():
    try:
        services = execute_query('SELECT * FROM services')
        return jsonify(services), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/contact', methods=['GET'])
def get_contact():
    try:
        contact = execute_query('SELECT * FROM contact_info ORDER BY id DESC LIMIT 1', one=True)
        if contact:
            return jsonify(contact), 200
        else:
            return jsonify({}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Missing payload"}), 400
            
        name = data.get('userName', '').strip()
        email = data.get('userEmail', '').strip()
        phone = data.get('userPhone', '').strip()
        password = data.get('userPass', '').strip()
        
        if not name or not email or not phone or not password:
            return jsonify({"error": "All fields are required"}), 400
            
        if len(password) < 6:
            return jsonify({"error": "Password must be at least 6 characters"}), 400
            
        execute_query('''
            INSERT INTO registrations (name, email, phone, password)
            VALUES (?, ?, ?, ?)
        ''', (name, email, phone, password), commit=True)
        
        return jsonify({"message": "Registration successful"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ----------------- ADMIN API ENDPOINTS -----------------

@app.route('/api/admin/registrations', methods=['GET'])
def admin_registrations():
    try:
        registrations = execute_query('SELECT id, name, email, phone, created_at FROM registrations ORDER BY id DESC')
        return jsonify(registrations), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/wheels', methods=['POST'])
def add_wheel():
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        category = data.get('category', '').strip()
        image_url = data.get('image_url', '').strip()
        description = data.get('description', '').strip()
        size = data.get('size', '').strip()
        finishes = data.get('finishes', '').strip()
        price = float(data.get('price', 0))
        
        if not name or price <= 0:
            return jsonify({"error": "Valid name and price are required"}), 400
            
        if not image_url:
            image_url = "https://images.unsplash.com/photo-1549399542-7e3f8b79c341?auto=format&fit=crop&w=600&q=80"
            
        execute_query('''
            INSERT INTO wheels (name, category, image_url, description, size, finishes, price)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (name, category, image_url, description, size, finishes, price), commit=True)
        
        return jsonify({"message": "Wheel added successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/wheels/<int:wheel_id>', methods=['DELETE'])
def delete_wheel(wheel_id):
    try:
        execute_query('DELETE FROM wheels WHERE id = ?', (wheel_id,), commit=True)
        return jsonify({"message": "Wheel deleted successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/services', methods=['POST'])
def add_service():
    try:
        data = request.get_json()
        icon = data.get('icon', '🛠️').strip()
        title = data.get('title', '').strip()
        description = data.get('description', '').strip()
        
        if not title:
            return jsonify({"error": "Service title is required"}), 400
            
        execute_query('''
            INSERT INTO services (icon, title, description)
            VALUES (?, ?, ?)
        ''', (icon, title, description), commit=True)
        
        return jsonify({"message": "Service added successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/services/<int:service_id>', methods=['DELETE'])
def delete_service(service_id):
    try:
        execute_query('DELETE FROM services WHERE id = ?', (service_id,), commit=True)
        return jsonify({"message": "Service deleted successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/contact', methods=['POST'])
def update_contact():
    try:
        data = request.get_json()
        support_email = data.get('support_email', '').strip()
        office_address = data.get('office_address', '').strip()
        phone = data.get('phone', '').strip()
        
        if not support_email or not office_address or not phone:
            return jsonify({"error": "All fields are required"}), 400
            
        execute_query('DELETE FROM contact_info', commit=True)
        execute_query('''
            INSERT INTO contact_info (support_email, office_address, phone)
            VALUES (?, ?, ?)
        ''', (support_email, office_address, phone), commit=True)
        
        return jsonify({"message": "Contact info updated successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/recommend', methods=['POST'])
def recommend_wheel():
    try:
        data = request.get_json() or {}
        car_type = data.get('carType', 'Sport Sedan')
        usage_type = data.get('usageType', 'Street Performance')
        budget = float(data.get('budget', 500.0))
        preferred_size = data.get('wheelSize', '19"')
        
        # Clean size representation (e.g. 19" -> 19)
        size_num = preferred_size.replace('"', '').strip()
        
        # Query wheels
        wheels = execute_query('SELECT * FROM wheels')
        
        # Filter by budget first
        affordable_wheels = [w for w in wheels if float(w['price']) <= budget]
        if not affordable_wheels:
            # Fallback to cheapest wheel if budget is too low
            affordable_wheels = sorted(wheels, key=lambda w: float(w['price']))[:1]
            
        # Match based on usage / car type
        best_match = None
        if usage_type == 'Off-Road Adventure' or car_type == 'Luxury SUV':
            # Try to find SUV/Offroad wheel
            suv_wheels = [w for w in affordable_wheels if 'offroad' in w['name'].lower() or 'suv' in w['category'].lower()]
            if suv_wheels:
                best_match = suv_wheels[0]
        elif usage_type == 'Track Day':
            # Try to find performance/racing wheel
            track_wheels = [w for w in affordable_wheels if 'racing' in w['category'].lower() or 'monoblock' in w['name'].lower() or 'f1' in w['name'].lower()]
            if track_wheels:
                best_match = track_wheels[0]
                
        if not best_match:
            # Match by price - closest to budget without exceeding
            best_match = sorted(affordable_wheels, key=lambda w: abs(float(w['price']) - budget))[0]
            
        # Determine tire specs based on size and vehicle type
        tire_specs = "245/40 R" + size_num
        if car_type == "Luxury SUV":
            tire_specs = "275/45 R" + size_num + " SUV Heavy Load"
        elif car_type == "Electric Supercar":
            tire_specs = "Front: 245/35 ZR" + size_num + " | Rear: 295/30 ZR" + size_num + " (EV Optimized)"
        elif car_type == "Muscle Car":
            tire_specs = "Front: 245/40 ZR" + size_num + " | Rear: 275/35 ZR" + size_num + " Radial Performance"
            
        # Calculate dynamic performance scores
        is_flow_form = "flow form" in best_match['name'].lower()
        is_monoblock = "monoblock" in best_match['name'].lower()
        is_offroad = "offroad" in best_match['name'].lower()
        
        try:
            size_val = int(size_num)
        except ValueError:
            size_val = 19
            
        # Calculations: larger wheel size improves handling but decreases comfort
        handling = 75 + (size_val - 18) * 5
        comfort = 90 - (size_val - 18) * 7
        durability = 80
        weight_saving = 8.0
        
        if is_flow_form:
            weight_saving = 18.5 + (20 - size_val) * 1.5
            handling += 8
            durability += 5
        elif is_monoblock:
            weight_saving = 22.0
            handling += 12
            durability += 15
        elif is_offroad:
            weight_saving = 3.0 # Heavy duty
            comfort += 5
            durability += 20
            handling -= 5
            
        # Clamp scores
        handling = min(100, max(50, handling))
        comfort = min(100, max(40, comfort))
        durability = min(100, max(60, durability))
        
        style = 85 + (size_val - 18) * 3
        style = min(100, style)
        
        justification = (
            f"Based on your driving profile ({usage_type}) and vehicle style ({car_type}), the Python API recommends the "
            f"**{best_match['name']}** in {preferred_size}. "
        )
        
        if is_flow_form or is_monoblock:
            justification += (
                f"Its lightweight construction reduces unsprung mass by approximately {weight_saving:.1f}%, "
                f"which will significantly improve steering response and reduce turbo lag on acceleration."
            )
        elif is_offroad:
            justification += (
                f"Engineered with a heavy-duty load rating, this configuration is optimized for rough terrain. "
                f"The recommended high-sidewall {tire_specs} tires provide maximum impact cushioning and off-road traction."
            )
        else:
            justification += (
                f"This choice offers a perfect balance of premium styling and everyday road comfort, "
                f"fitting within your budget of ${budget:.2f} per wheel."
            )
            
        return jsonify({
            "success": True,
            "wheel": best_match,
            "tireSpecs": tire_specs,
            "performance": {
                "weightSaving": round(weight_saving, 1),
                "handling": int(handling),
                "comfort": int(comfort),
                "durability": int(durability),
                "style": int(style)
            },
            "justification": justification
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/weather', methods=['GET'])
def get_weather():
    import urllib.request
    import urllib.parse
    import json
    try:
        city = request.args.get('city', 'New York').strip()
        if not city:
            return jsonify({"error": "City parameter is required"}), 400
            
        # 1. Geocoding request
        geocoding_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(city)}&count=1&language=en&format=json"
        
        req = urllib.request.Request(
            geocoding_url, 
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        with urllib.request.urlopen(req) as response:
            geo_data = json.loads(response.read().decode())
            
        if not geo_data.get('results'):
            return jsonify({"error": f"City '{city}' not found. Please check spelling."}), 404
            
        location = geo_data['results'][0]
        lat = location['latitude']
        lon = location['longitude']
        resolved_name = location['name']
        country = location.get('country', '')
        timezone = location.get('timezone', 'auto')
        
        # 2. Weather forecast request
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}"
            f"&current_weather=true"
            f"&daily=weathercode,temperature_2m_max,temperature_2m_min,apparent_temperature_max,apparent_temperature_min,uv_index_max,precipitation_probability_max,windspeed_10m_max"
            f"&hourly=temperature_2m,precipitation_probability,weathercode"
            f"&timezone={urllib.parse.quote(timezone)}"
        )
        
        req_weather = urllib.request.Request(
            weather_url,
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        with urllib.request.urlopen(req_weather) as response_weather:
            weather_data = json.loads(response_weather.read().decode())
            
        current = weather_data.get('current_weather', {})
        daily = weather_data.get('daily', {})
        hourly = weather_data.get('hourly', {})
        
        # 3. Compute AI Weather Alerts & Insights
        alerts = []
        
        # Temp checks
        curr_temp = current.get('temperature', 20)
        max_temp_today = daily.get('temperature_2m_max', [20])[0]
        min_temp_today = daily.get('temperature_2m_min', [15])[0]
        uv_max_today = daily.get('uv_index_max', [0])[0]
        wind_max_today = daily.get('windspeed_10m_max', [0])[0]
        precip_prob_today = daily.get('precipitation_probability_max', [0])[0]
        
        if max_temp_today > 35:
            alerts.append({
                "type": "heat",
                "severity": "high",
                "title": "Extreme Heat Warning",
                "message": f"High temperatures expected to reach {max_temp_today}°C. Limit direct sun exposure, stay hydrated, and check on vulnerable individuals."
            })
        elif min_temp_today < 0:
            alerts.append({
                "type": "freeze",
                "severity": "medium",
                "title": "Freezing Temperature Warning",
                "message": f"Freezing conditions overnight dropping to {min_temp_today}°C. Ensure pets are indoors and protect delicate plants."
            })
            
        if uv_max_today >= 7:
            alerts.append({
                "type": "uv",
                "severity": "medium",
                "title": "High UV Radiation Alert",
                "message": f"Maximum UV Index of {uv_max_today} is predicted. Wear sunscreen (SPF 30+), hats, and sunglasses during midday hours."
            })
            
        if wind_max_today > 30:
            alerts.append({
                "type": "wind",
                "severity": "low",
                "title": "Wind Advisory",
                "message": f"Expect gusts up to {wind_max_today} km/h. Secure loose outdoor items."
            })
            
        if precip_prob_today > 70:
            alerts.append({
                "type": "rain",
                "severity": "medium",
                "title": "High Precipitation Probability",
                "message": f"Significant likelihood of rain ({precip_prob_today}% chance). Adjust outdoor plans."
            })
            
        # Default alert if weather is pleasant
        if not alerts:
            alerts.append({
                "type": "pleasant",
                "severity": "info",
                "title": "Pleasant Weather Conditions",
                "message": "No hazardous weather anomalies detected. Excellent conditions for general outdoor plans."
            })
            
        # Lifestyle suggestions
        # Sports Suitability
        if precip_prob_today > 40 or curr_temp < 5 or curr_temp > 35 or wind_max_today > 25:
            sports = "⚠️ Indoor Workout Recommended. Current atmospheric levels are sub-optimal for outdoor heavy training."
        else:
            sports = "🟢 Excellent for Outdoor Athletics. Moderate winds and comfortable temperatures provide optimal running/cycling conditions."
            
        # Clothing Suggestion
        if curr_temp < 10:
            clothing = "❄️ Wrap up warm: Heavy winter coat, thermal layers, scarf, and insulated footwear recommended."
        elif curr_temp < 18:
            clothing = "🧥 Layered styling: A light jacket, windbreaker, or sweater over comfortable inner layers."
        elif curr_temp < 28:
            clothing = "👕 Light clothing: Breathable cotton shirts, jeans, or shorts. Comfortable for standard outdoor tasks."
        else:
            clothing = "☀️ Heat ventilation: Loose-fitting light summer clothing. Wear sunglasses, a cap, and stay in shade."
            
        # Activity ideas
        activities = []
        if curr_temp >= 15 and curr_temp <= 28 and precip_prob_today < 30:
            activities = ["Hiking & Jogging", "Outdoor Dining", "Park Picnic", "Sightseeing Stroll"]
        else:
            activities = ["Visit a Museum", "Indoor Movie Night", "Gym Workout", "Library/Book Cafe Reading"]
            
        ai_insights = {
            "alerts": alerts,
            "lifestyle": {
                "sports": sports,
                "clothing": clothing,
                "activities": activities
            }
        }
        
        return jsonify({
            "success": True,
            "city": resolved_name,
            "country": country,
            "latitude": lat,
            "longitude": lon,
            "current": current,
            "daily": daily,
            "hourly": hourly,
            "ai_insights": ai_insights
        }), 200
        
    except Exception as e:
        return jsonify({"error": f"Failed to retrieve weather data: {str(e)}"}), 500

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")
    app.run(debug=True, port=5000)
