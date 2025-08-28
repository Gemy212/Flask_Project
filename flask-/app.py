from flask import Flask, render_template, request, redirect
from flask_mysqldb import MySQL

app = Flask(__name__)

# إعدادات الاتصال بقاعدة بيانات MySQL (غيّرها حسب إعداداتك)
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Gemy@25836'
app.config['MYSQL_DB'] = 'dump'

mysql = MySQL(app)

# عرض كل الطلاب + إضافة طالب
@app.route('/', methods=['GET', 'POST'])
def index():
    cur = mysql.connection.cursor()

    # البحث عن طالب
    search_query = request.args.get('search')

    if request.method == 'POST':
        # إضافة طالب
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        department = request.form['department']
        enrollment_date = request.form['enrollment_date']

        try:
            cur.execute("""
                INSERT INTO students (name, email, phone, department, enrollment_date)
                VALUES (%s, %s, %s, %s, %s)
            """, (name, email, phone, department, enrollment_date))
            mysql.connection.commit()
        except Exception as e:
            cur.close()
            return f"Error adding student: {e}"

        cur.close()
        return redirect('/')

    else:
        # إذا فيه بحث بالاسم
        if search_query:
            cur.execute("SELECT * FROM students WHERE name LIKE %s ORDER BY enrollment_date DESC", ('%' + search_query + '%',))
        else:
            cur.execute("SELECT * FROM students ORDER BY enrollment_date DESC")

        rows = cur.fetchall()
        cur.close()

        students = [
            {
                "id": row[0],
                "name": row[1],
                "email": row[2],
                "phone": row[3],
                "department": row[4],
                "enrollment_date": row[5]
            }
            for row in rows
        ]
        return render_template('index.html', students=students, search_query=search_query or '')

# حذف طالب
@app.route('/delete/<int:id>')
def delete(id):
    cur = mysql.connection.cursor()
    try:
        cur.execute("DELETE FROM students WHERE id = %s", (id,))
        mysql.connection.commit()
    except Exception as e:
        cur.close()
        return f"Error deleting student: {e}"
    cur.close()
    return redirect('/')

# تعديل بيانات طالب
@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        department = request.form['department']
        enrollment_date = request.form['enrollment_date']

        try:
            cur.execute("""
                UPDATE students
                SET name=%s, email=%s, phone=%s, department=%s, enrollment_date=%s
                WHERE id=%s
            """, (name, email, phone, department, enrollment_date, id))
            mysql.connection.commit()
        except Exception as e:
            cur.close()
            return f"Error updating student: {e}"
        cur.close()
        return redirect('/')
    else:
        cur.execute("SELECT * FROM students WHERE id = %s", (id,))
        row = cur.fetchone()
        cur.close()
        if row:
            student = {
                "id": row[0],
                "name": row[1],
                "email": row[2],
                "phone": row[3],
                "department": row[4],
                "enrollment_date": row[5]
            }
            return render_template('update.html', student=student)
        else:
            return "Student not found", 404


if __name__ == "__main__":
    app.run(debug=True)
