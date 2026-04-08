from flask import Flask, request, jsonify
from flask_mysqldb import MySQL
import re

app = Flask(__name__)

# 🔹 MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = '1234'   # ✅ your password
app.config['MYSQL_DB'] = 'student_db'

mysql = MySQL(app)

# 🔹 Home Route (to avoid "Not Found")
@app.route('/')
def home():
    return "Student CRUD API is Running ✅"


# ------------------ VALIDATION FUNCTION ------------------
def is_valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email)


# ------------------ CREATE ------------------
@app.route('/students', methods=['POST'])
def add_student():
    data = request.json

    name = data.get('name')
    email = data.get('email')
    age = data.get('age')

    # 🔸 Validation
    if not name or not email or not age:
        return jsonify({'error': 'All fields are required'}), 400

    if not is_valid_email(email):
        return jsonify({'error': 'Invalid email format'}), 400

    if int(age) <= 0:
        return jsonify({'error': 'Age must be positive'}), 400

    try:
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO student(name, email, age) VALUES(%s,%s,%s)",
            (name, email, age)
        )
        mysql.connection.commit()
        cur.close()

        return jsonify({'message': 'Student added successfully'}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ------------------ READ ------------------
@app.route('/students', methods=['GET'])
def get_students():
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM student")
        data = cur.fetchall()
        cur.close()

        students = []
        for row in data:
            students.append({
                'id': row[0],
                'name': row[1],
                'email': row[2],
                'age': row[3]
            })

        return jsonify(students)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ------------------ UPDATE ------------------
@app.route('/students/<int:id>', methods=['PUT'])
def update_student(id):
    data = request.json

    name = data.get('name')
    email = data.get('email')
    age = data.get('age')

    if not name or not email or not age:
        return jsonify({'error': 'All fields required'}), 400

    if not is_valid_email(email):
        return jsonify({'error': 'Invalid email format'}), 400

    if int(age) <= 0:
        return jsonify({'error': 'Age must be positive'}), 400

    try:
        cur = mysql.connection.cursor()
        cur.execute(
            "UPDATE student SET name=%s, email=%s, age=%s WHERE id=%s",
            (name, email, age, id)
        )
        mysql.connection.commit()
        cur.close()

        return jsonify({'message': 'Student updated successfully'})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ------------------ DELETE ------------------
@app.route('/students/<int:id>', methods=['DELETE'])
def delete_student(id):
    try:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM student WHERE id=%s", (id,))
        mysql.connection.commit()
        cur.close()

        return jsonify({'message': 'Student deleted successfully'})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ------------------ RUN ------------------
if __name__ == '__main__':
    app.run(debug=True)