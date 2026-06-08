import eventlet
eventlet.monkey_patch()

from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, jsonify, make_response
from pymysql.cursors import DictCursor
import requests
import pymysql
from flask_socketio import SocketIO, emit
from datetime import datetime
import traceback
import logging
from markupsafe import Markup
import os
import secrets
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from urllib.parse import unquote
import pandas as pd
from flask import send_file
import time
# กำหนดพาธที่เก็บไฟล์อัพโหลด
UPLOAD_FOLDER_joinpackage = 'static/upload/joinpackage/main'
UPLOAD_FOLDER_joinpackage_PHOTO = 'static/upload/joinpackage/indetail'
UPLOAD_FOLDER_CHINAROUTE = 'static/upload/route/main'
UPLOAD_FOLDER_CHINAROUTE_PHOTO = 'static/upload/route/indetail'
UPLOAD_FOLDER_blogs = 'static/upload/blogs/main'
UPLOAD_FOLDER_blogs_INDETAIL = 'static/upload/blogs/indetail'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg','webp','svg', 'gif'}

app = Flask(__name__)
app.secret_key = "testsatanlogin"
socketio = SocketIO(app, async_mode='eventlet')
app.config['UPLOAD_FOLDER_joinpackage'] = UPLOAD_FOLDER_joinpackage
app.config['UPLOAD_FOLDER_joinpackage_PHOTO'] = UPLOAD_FOLDER_joinpackage_PHOTO
app.config['UPLOAD_FOLDER_CHINAROUTE'] = UPLOAD_FOLDER_CHINAROUTE
app.config['UPLOAD_FOLDER_CHINAROUTE_PHOTO'] = UPLOAD_FOLDER_CHINAROUTE_PHOTO
app.config['UPLOAD_FOLDER_blogs'] = UPLOAD_FOLDER_blogs
app.config['UPLOAD_FOLDER_blogs_INDETAIL'] = UPLOAD_FOLDER_blogs_INDETAIL
app.config['ALLOWED_EXTENSIONS'] = ALLOWED_EXTENSIONS
# ฟังก์ชันตรวจสอบประเภทไฟล์ที่อัปโหลด
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.template_filter('file_exists')
def file_exists_filter(filepath):
    return os.path.exists(filepath)
    
# ฟังก์ชันเชื่อมต่อกับฐานข้อมูล
def connect_to_db():
    try:
        conn = pymysql.connect(
            host="27.254.134.38",
            user="adminjapantravel",
            password="YcZTXsTPhzeF4Epn",
            db="siamsantajapantravel",
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            port=3306

        )
        return conn
    except Exception as err:
        print("❌ Connection Failed:", err)
        return None


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        fullName = request.form['fullName']
        username = request.form['username']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        gender = request.form['gender']

        # ตรวจสอบว่า username ซ้ำหรือไม่
        conn = connect_to_db()
        if conn is None:
            flash("Database connection failed!", "danger")
            return redirect(url_for('register'))

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM user WHERE username = %s", (username,))
            existing_user = cursor.fetchone()

            if existing_user:
                flash("Username already exists. Please choose another.", "danger")
                return redirect(url_for('register'))

            # ตรวจสอบรหัสผ่านให้ตรงกัน
            if password != confirm_password:
                flash("Passwords do not match!", "danger")
                return redirect(url_for('register'))

            # เข้ารหัสรหัสผ่าน
            hashed_password = generate_password_hash(password)

            # บันทึกข้อมูลผู้ใช้ใหม่
            cursor.execute(
                "INSERT INTO user (fullName, username, email, phone, password, gender,confirm_password) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (fullName, username, email, phone, hashed_password, gender, confirm_password)
            )
            conn.commit()

            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))

        except Exception as e:
            print("Error:", e)
            flash("An error occurred while registering. Please try again later.", "danger")
            return redirect(url_for('register'))

        finally:
            conn.close()

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        connection = connect_to_db()
        cursor = connection.cursor()  # ❌ ลบ dictionary=True เพราะใช้ DictCursor แล้ว
        cursor.execute("SELECT * FROM user WHERE username=%s", (username,))
        user = cursor.fetchone()
        connection.close()

        if user and check_password_hash(user['password'], password):
            session['user'] = {
                'user_ID': user['user_ID'],
                'username': user['username'],
                'fullName': user['fullName']
            }
            flash("Login Success!", "success")
            return redirect(url_for('admin'))
        else:
            flash("Invalid username or password", "danger")
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
def home():
    conn = connect_to_db()
    if conn is None:
        return "❌ ไม่สามารถเชื่อมต่อฐานข้อมูลได้"
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM route ORDER BY id DESC LIMIT 4")
    chinaroutes = cursor.fetchall()

    cursor.execute("SELECT * FROM packagestourjoin ORDER BY id DESC LIMIT 8")
    packagestourjoin = cursor.fetchall()

    cursor.execute("SELECT * FROM blog ORDER BY id DESC LIMIT 3")
    blog = cursor.fetchall()

    cursor.close()
    conn.close()
    
    return render_template('index.html', chinaroutes=chinaroutes, packagestourjoin=packagestourjoin, blog=blog)

@app.route('/privatetour')
def privatetour():
    return render_template('privatetour.html')

@app.route('/chinatravelguide')
def chinatravelguide():
    return render_template('chinatravelguide.html')

@app.route('/standard')
def standard():
    conn = connect_to_db()
    if conn is None:
        return "❌ ไม่สามารถเชื่อมต่อฐานข้อมูลได้"
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM route ORDER BY id DESC LIMIT 4")
    chinaroutes = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template('standard.html', chinaroutes=chinaroutes)

@app.route('/premium')
def premium():
    conn = connect_to_db()
    if conn is None:
        return "❌ ไม่สามารถเชื่อมต่อฐานข้อมูลได้"
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM route ORDER BY id DESC LIMIT 4")
    chinaroutes = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template('premium.html', chinaroutes=chinaroutes)

@app.route('/gold')
def gold():
    conn = connect_to_db()
    if conn is None:
        return "❌ ไม่สามารถเชื่อมต่อฐานข้อมูลได้"
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM route ORDER BY id DESC LIMIT 4")
    chinaroutes = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template('gold.html', chinaroutes=chinaroutes)

@app.route('/premiumvvip')
def premiumvvip():
    conn = connect_to_db()
    if conn is None:
        return "❌ ไม่สามารถเชื่อมต่อฐานข้อมูลได้"
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM route ORDER BY id DESC LIMIT 4")
    chinaroutes = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template('premiumvvip.html', chinaroutes=chinaroutes)


@app.route('/tourgroup')
def tourgroup():
    return render_template('tourgroup.html')

@app.route('/review')
def review():
    albums = [
        {
            "folder": "album1", "name": "กรุ๊ปคุณ มายด์ และครอบครัว"
        },
        {
            "folder": "album2", "name": "กรุ๊ปคุณ เนย"
        },
        {
            "folder": "album3", "name": "กรุ๊ปคุณ สมการ"
        },
        {
            "folder": "album4", "name": "กรุ๊ปคุณ สุชาดา และครอบครัว"
        },
        {
            "folder": "album5", "name": "กรุ๊ปคุณ สุมณฑา"
        },
        {
            "folder": "album6", "name": "กรุ๊ปคุณ ปู"
        },
        {
            "folder": "album7", "name": "กรุ๊ปคุณ จุ๊บ"
        },
        {
            "folder": "album8", "name": "กรุ๊ปคุณ ปู"
        },
        {
            "folder": "album9", "name": "กรุ๊ปคุณป็อป และคณะ"
        },
        {
            "folder": "album10", "name": "กรุ๊ปคุณ อนุวัฒน์ และครอบครัว"
        },
        {
            "folder": "album11", "name": "กรุ๊ปคุณ แม่นงเยาว์"
        }
    ]

    # แบ่งหน้า: 8 อัลบั้มต่อหน้า
    per_page = 8
    page = int(request.args.get('page', 1))
    total_pages = (len(albums) + per_page - 1) // per_page
    start = (page - 1) * per_page
    end = start + per_page
    paginated_albums = albums[start:end]

    return render_template(
        'review.html',
        albums=paginated_albums,
        page=page,
        total_pages=total_pages
    )


@app.route('/carprivate')
def carprivate():
    return render_template('carprivate.html')

@app.route('/privatetourpackages')
def privatetourpackages():
    conn = connect_to_db()
    if conn is None:
        return "❌ ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

    page = int(request.args.get('page', 1))
    per_page = 8
    offset = (page - 1) * per_page

    city_filter = request.args.get('city')
    duration_filter = request.args.get('duration')
    category_filter = request.args.get('category')

    base_query = "SELECT * FROM route"
    filters = []
    params = []

    if city_filter:
        filters.append("city = %s")
        params.append(city_filter)
    if duration_filter:
        filters.append("duration = %s")
        params.append(duration_filter)
    if category_filter:
        filters.append("Category = %s")
        params.append(category_filter)

    if filters:
        base_query += " WHERE " + " AND ".join(filters)

    # ดึงข้อมูลรายการในหน้านี้
    query = base_query + " ORDER BY id DESC LIMIT %s OFFSET %s"
    cursor = conn.cursor()
    cursor.execute(query, params + [per_page, offset])
    chinaroutes = cursor.fetchall()

    # จำนวนที่แสดงในหน้านี้
    displayed_count = len(chinaroutes)

    # นับจำนวนที่ผ่านการกรองทั้งหมด
    filtered_count_query = "SELECT COUNT(*) as total FROM route"
    if filters:
        filtered_count_query += " WHERE " + " AND ".join(filters)
    cursor.execute(filtered_count_query, params)
    filtered_count = cursor.fetchone()['total']

    # คำนวณจำนวนหน้าทั้งหมดตามที่กรอง
    total_pages = (filtered_count + per_page - 1) // per_page

    # ดึงค่าฟิลเตอร์เพื่อใช้ใน dropdown
    cursor.execute("SELECT DISTINCT city FROM route ORDER BY city ASC")
    cities = [row['city'] for row in cursor.fetchall()]
    cursor.execute("SELECT DISTINCT duration FROM route ORDER BY duration ASC")
    durations = [row['duration'] for row in cursor.fetchall()]
    cursor.execute("SELECT DISTINCT Category FROM route ORDER BY Category ASC")
    categories = [row['Category'] for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return render_template(
        'privatetourpackages.html',
        chinaroutes=chinaroutes,
        cities=cities,
        durations=durations,
        categories=categories,
        total_pages=total_pages,
        current_page=page,
        filtered_count=filtered_count,      # ทั้งหมดที่ผ่านการกรอง
        displayed_count=displayed_count     # ที่แสดงในหน้านี้จริง
    )


def get_chinaroute_by_programcode(programcode):
    conn = connect_to_db()
    if conn is None:
        return None

    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM route WHERE programcode = %s"
            cursor.execute(sql, (programcode,))
            result = cursor.fetchone()
        return result
    except Exception as e:
        print("❌ Query Failed:", e)
        return None
    finally:
        conn.close()

@app.route('/view_route/<programcode>')
def view_route(programcode):
    conn = connect_to_db()
    if conn is None:
        return "❌ ไม่สามารถเชื่อมต่อฐานข้อมูลได้"
    
    chinaroute_data = get_chinaroute_by_programcode(programcode)
    if not chinaroute_data:
        print("❌ ไม่พบข้อมูลสำหรับ programcode:", programcode)
        return redirect(url_for('privatetourpackages'))  
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM route ORDER BY id DESC LIMIT 4")
    chinaroutes = cursor.fetchall()

    return render_template('view_route.html', chinaroute=chinaroute_data, chinaroutes=chinaroutes)


def get_jointours_by_programcode(code):
    conn = connect_to_db()
    if conn is None:
        return None

    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM packagestourjoin WHERE code = %s"
            cursor.execute(sql, (code,))
            result = cursor.fetchone()
        return result
    except Exception as e:
        print("❌ Query Failed:", e)
        return None
    finally:
        conn.close()

@app.route('/view_jointours/<code>')
def view_jointours(code):
    conn = connect_to_db()
    if conn is None:
        return "❌ ไม่สามารถเชื่อมต่อฐานข้อมูลได้"
    
    jointours_data = get_jointours_by_programcode(code)
    if not jointours_data:
        print("❌ ไม่พบข้อมูลสำหรับ code:", code)
        return redirect(url_for('jointours')) 
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM packagestourjoin ORDER BY id DESC LIMIT 3")
    jointour = cursor.fetchall()


    return render_template('view_jointours.html', jointours=jointours_data, jointour=jointour)

@app.route('/jointours')
def jointours():
    conn = connect_to_db()
    if conn is None:
        return "❌ ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

    page = request.args.get('page', default=1, type=int)
    per_page = 9
    offset = (page - 1) * per_page

    # รับ filter
    city_filter = request.args.get('city')
    duration_filter = request.args.get('duration')
    airline_filter = request.args.get('airline')
    month_filter = request.args.get('month')
    price_range = request.args.get('price_range')
    code_filter = request.args.get('code')

    # สร้าง query
    query = "SELECT * FROM packagestourjoin"
    filters = []
    params = []

    if code_filter:
        filters.append("code = %s")
        params.append(code_filter)
    if city_filter:
        filters.append("city = %s")
        params.append(city_filter)
    if duration_filter:
        filters.append("duration = %s")
        params.append(duration_filter)
    if airline_filter:
        filters.append("airline = %s")
        params.append(airline_filter)
    if month_filter:
        filters.append("FIND_IN_SET(%s, month) > 0")
        params.append(month_filter)
    if price_range:
        filters.append("price <= %s")
        params.append(price_range)

    if filters:
        query += " WHERE " + " AND ".join(filters)

    # นับจำนวนที่ match filter
    count_query = f"SELECT COUNT(*) as total FROM ({query}) AS filtered"
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute(count_query, params)
    total_count = cursor.fetchone()['total']

    # เพิ่มการแบ่งหน้า
    query += " ORDER BY id DESC LIMIT %s OFFSET %s"
    cursor.execute(query, params + [per_page, offset])
    jointours = cursor.fetchall()

    # ดึงค่าทั้งหมดสำหรับ filter dropdown
    cursor.execute("SELECT DISTINCT city FROM packagestourjoin ORDER BY city ASC")
    cities = [row['city'] for row in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT duration FROM packagestourjoin ORDER BY duration ASC")
    durations = [row['duration'] for row in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT airline FROM packagestourjoin ORDER BY airline ASC")
    airlines = [row['airline'] for row in cursor.fetchall()]

    # ให้ใช้รายชื่อเดือนคงที่แบบเรียงถูกต้องแทนดึงจาก DB (แนะนำ)
    months = ['มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน',
              'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม']

    total_pages = (total_count + per_page - 1) // per_page

    cursor.close()
    conn.close()

    return render_template(
        'jointours.html',
        jointours=jointours,
        cities=cities,
        durations=durations,
        airlines=airlines,
        months=months,
        total_count=total_count,
        filtered_count=len(jointours),
        current_page=page,
        total_pages=total_pages
    )

@app.route('/china/ปักกิ่ง')
def china_peking():
    conn = connect_to_db()
    if conn:
        try:
            with conn.cursor() as cursor:
                sql = "SELECT * FROM chinaroute WHERE city = %s"
                cursor.execute(sql, ('ปักกิ่ง',))
                chinaroutes = cursor.fetchall()
            conn.close()
            return render_template('china/peking.html', chinaroutes=chinaroutes)
        except Exception as e:
            print("❌ Query Failed:", e)
            return "เกิดข้อผิดพลาดในการดึงข้อมูล"
    else:
        return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/คุนหมิง')
def china_kunming():
    conn = connect_to_db()
    if conn:
        try:
            with conn.cursor() as cursor:
                sql = "SELECT * FROM chinaroute WHERE city = %s"
                cursor.execute(sql, ('คุนหมิง',))
                chinaroutes = cursor.fetchall()
            conn.close()
            return render_template('china/kunming.html', chinaroutes=chinaroutes)
        except Exception as e:
            print("❌ Query Failed:", e)
            return "เกิดข้อผิดพลาดในการดึงข้อมูล"
    else:
        return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/เซี่ยงไฮ้')
def china_shanghai():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('เซี่ยงไฮ้',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/shanghai.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/ลี่เจียง')
def china_lijiang():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('ลี่เจียง',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/lijiang.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/ซีอาน')
def china_xian():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('ซีอาน',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/xian.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/จางเจียเจี้ย')
def china_zhangjiajie():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('จางเจียเจี้ย',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/zhangjiajie.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/เฉิงตู')
def china_chengdu():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('เฉิงตู',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/chengdu.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/เซินเจิ้น')
def china_shenzhen():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('เซินเจิ้น',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/shenzhen.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/หางโจว')
def china_hangzhou():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('หางโจว',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/hangzhou.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/กวางโจว')
def china_guangzhou():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('กวางโจว',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/guangzhou.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/ฉงซิ่ง')
def china_changxing():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('ฉงซิ่ง',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/changxing.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/china/กุ้ยหลิน')
def china_guilin():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('กุ้ยหลิน',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/guilin.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"
        
@app.route('/china/ฮาร์บิน')
def china_harbin():
        conn = connect_to_db()
        if conn:
            try:
                with conn.cursor() as cursor:
                    sql = "SELECT * FROM chinaroute WHERE city = %s"
                    cursor.execute(sql, ('ฮาร์บิน',))
                    chinaroutes = cursor.fetchall()
                conn.close()
                return render_template('china/harbin.html', chinaroutes=chinaroutes)
            except Exception as e:
                print("❌ Query Failed:", e)
                return "เกิดข้อผิดพลาดในการดึงข้อมูล"
        else:
            return "ไม่สามารถเชื่อมต่อฐานข้อมูลได้"

@app.route('/promotion')
def promotion():
    return render_template('promotion.html')

@app.route('/reviews')
def reviews():
    return render_template('reviews.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/travelguide')
def travelguide():
    return render_template('travelguide.html')

@app.route('/test')
def test():
    return render_template('test.html')


@app.route('/submit_test', methods=['POST'])
def submit_test():
    name = request.form.get('name')
    city = request.form.get('details')  
    conn = connect_to_db()
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO test (name, city)
                VALUES (%s, %s)
            """, (name, city))
            conn.commit()
        conn.close()

    return redirect(url_for('test'))  

@app.route('/blog')
def blog():
    conn = connect_to_db()
    if conn is None:
        return "Database connection failed", 500

    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("SELECT * FROM blog ORDER BY id DESC")
    blogs = cursor.fetchall()

    featured_blog = blogs[0] if blogs else None


    sub_featured_blogs = blogs[1:4] if len(blogs) > 1 else []

    latest_mobile_blogs = blogs[:5] 

    categories = ['ซานต้าพากิน', 'ซานต้าพาเที่ยว', 'ซานต้าพาพักผ่อน', 'ซานต้าพาช้อป', 'ซานต้าพามู','ซานต้าพารู้']


    category_data = {cat: [] for cat in categories}
    for blog in blogs:
        if blog['category'] in category_data:
            category_data[blog['category']].append(blog)

    latest_blogs = blogs[:4]

    cursor.close()
    conn.close()

    return render_template(
        'blog.html',
        blogs=blogs,
        latest_mobile_blogs=latest_mobile_blogs,
        categories=categories,
        latest_blogs=latest_blogs,
        featured_blog=featured_blog,
        sub_featured_blogs=sub_featured_blogs,
        category_data=category_data
    )

@app.route('/blog/category/<string:category>')
def show_category_full(category):
    page = int(request.args.get('page', 1))
    per_page = 9
    offset = (page - 1) * per_page

    conn = connect_to_db()
    if conn is None:
        return "Database connection failed", 500

    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM blog WHERE category = %s", (category,))
            total = cursor.fetchone()['total']
            total_pages = (total + per_page - 1) // per_page  # ปัดขึ้น

            cursor.execute("SELECT * FROM blog WHERE category = %s ORDER BY id DESC LIMIT %s OFFSET %s", 
                           (category, per_page, offset))
            blogs = cursor.fetchall()

        return render_template(
            'category_blogs.html',
            category=category,
            blogs=blogs,
            current_page=page,
            total_pages=total_pages
        )

    except Exception as e:
        print("Error:", e)
        return "Internal Server Error", 500
    finally:
        conn.close()


@app.route('/view_blog/<path:title>')
def view_blog(title):
    conn = connect_to_db()
    if conn is None:
        return "Database connection failed", 500

    try:
        # แปลงค่าจาก URL ให้กลับเป็นชื่อบทความที่แท้จริง
        decoded_title = unquote(title).replace('-', ' ')

        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT * FROM blog WHERE title = %s", (decoded_title,))
            blog = cursor.fetchone()

        with conn.cursor(pymysql.cursors.DictCursor) as cursor2:
            cursor2.execute("SELECT * FROM blog ORDER BY id DESC LIMIT 5")
            latest_blogs = cursor2.fetchall()

        categories = ['ซานต้าพากิน', 'ซานต้าพาเที่ยว', 'ซานต้าพาพักผ่อน', 'ซานต้าพาช้อป', 'ซานต้าพามู','ซานต้าพารู้']
        
        if blog:
            return render_template('view_blog.html', blog=blog, categories=categories, latest_blogs=latest_blogs)
        else:
            return "Blog not found", 404

    except Exception as e:
        print("Error:", e)
        return "Internal Server Error", 500
    finally:
        conn.close()

@app.route('/blog_eat')
def blog_eat():
    # Logic สำหรับหน้า "ซานต้าพากิน"
    return render_template('blog_eat.html')

@app.route('/blog_trip')
def blog_trip():
    # Logic สำหรับหน้า "ซานต้าพาเที่ยว"
    return render_template('blog_trip.html')

@app.route('/blog_rest')
def blog_rest():
    # Logic สำหรับหน้า "ซานต้าพาพักผ่อน"
    return render_template('blog_rest.html')

@app.route('/blog_shopping')
def blog_shopping():
    # Logic สำหรับหน้า "ซานต้าพาช้อป"
    return render_template('blog_shopping.html')

@app.route('/blog_moo')
def blog_moo():
    # Logic สำหรับหน้า "ซานต้าพามู"
    return render_template('blog_moo.html')

@app.route('/blog_educate')
def blog_educate():
    # Logic สำหรับหน้า "ซานต้าพารู้"
    return render_template('blog_educate.html')


@app.route('/admin')
def admin():
    if 'user' not in session:
        return redirect('/login')

    section = request.args.get('section', 'route')
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()

    per_page = 12

    routes = []
    jointours = []
    blogs = []

    total_pages = 1
    total_count = 0
    filtered_count = 0
    total_jointours = 0
    filtered_jointours = 0
    total_blogs = 0
    filtered_blogs = 0

    conn = connect_to_db()
    if conn:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            if section.startswith('edit_'):
                pass

            elif section == 'route':
                # ✅ นับจำนวนทั้งหมด
                cursor.execute("SELECT COUNT(*) AS total FROM route")
                result = cursor.fetchone()
                total_count = result['total'] if result else 0
                filtered_count = total_count

                total_pages = (filtered_count + per_page - 1) // per_page
                offset = (page - 1) * per_page

                # ✅ ดึงข้อมูล route จริง
                cursor.execute("""
                    SELECT id, name, city, duration, airline, Category, programcode,
                           highlight_travel, highlight_shop, highlight_eat, highlight_rest,
                           image_url, download_link, created_by, created_at
                    FROM route
                    ORDER BY id DESC
                    LIMIT %s OFFSET %s
                """, (per_page, offset))
                routes = cursor.fetchall()

            elif section == 'jointour':
                

                 # Query ทั้งหมด
                if q:
                    search = f"%{q}%"
                    cursor.execute("""
                        SELECT COUNT(*) AS total FROM packagestourjoin
                        WHERE name LIKE %s OR code LIKE %s OR city LIKE %s
                    """, (search, search, search))
                    result = cursor.fetchone()
                    filtered_jointours = result['total'] if result else 0
                else:
                    cursor.execute("SELECT COUNT(*) AS total FROM packagestourjoin")
                    result = cursor.fetchone()
                    filtered_jointours = result['total'] if result else 0

                total_jointours_query = "SELECT COUNT(*) AS total FROM packagestourjoin"
                cursor.execute(total_jointours_query)
                total_result = cursor.fetchone()
                total_jointours = total_result['total'] if total_result else 0

                total_pages = (filtered_jointours + per_page - 1) // per_page
                offset = (page - 1) * per_page

                if q:
                    cursor.execute("""
                    SELECT id, name, image_url, city, duration, airline, code, created_by
                    FROM packagestourjoin
                    WHERE name LIKE %s OR code LIKE %s OR city LIKE %s
                    ORDER BY id DESC
                    LIMIT %s OFFSET %s
                """, (search, search, search, per_page, offset))
                else:
                    cursor.execute("""
                    SELECT id, name, image_url, city, duration, airline, code, created_by
                    FROM packagestourjoin
                    ORDER BY id DESC
                    LIMIT %s OFFSET %s
                """, (per_page, offset))

                jointours = cursor.fetchall()

            elif section == 'blog':
                cursor.execute("SELECT COUNT(*) AS total FROM blog")
                result = cursor.fetchone()
                total_blogs = result['total'] if result else 0

                total_pages = (total_blogs + per_page - 1) // per_page
                offset = (page - 1) * per_page

                cursor.execute("""
                    SELECT id, title, category, image_main, created_by, created_at, updated_at
                    FROM blog
                    ORDER BY id DESC
                    LIMIT %s OFFSET %s
                """, (per_page, offset))
                blogs = cursor.fetchall()
                filtered_blogs = len(blogs)

        conn.close()

    return render_template("admin.html",
        routes=routes,
        jointours=jointours,
        blogs=blogs,
        section=section,
        user=session['user'],
        page=page,
        total_pages=total_pages,
        total_count=total_count,
        filtered_count=filtered_count,
        total_jointours=total_jointours,
        filtered_jointours=filtered_jointours,
        total_blogs=total_blogs,
        filtered_blogs=filtered_blogs,
        q=q 
    )


@app.route('/mark_contacted/<string:form_type>/<int:id>', methods=['POST'])
def mark_contacted(form_type, id):
    conn = connect_to_db()
    cursor = conn.cursor()

    try:
        if form_type == 'contact':
            cursor.execute("SELECT contacted FROM customers_contact WHERE id = %s", (id,))
        elif form_type == 'create':
            cursor.execute("SELECT contacted FROM customers_create WHERE id = %s", (id,))
        else:
            return jsonify({'status': 'error', 'message': 'Invalid form type'}), 400

        row = cursor.fetchone()
        if row is None:
            return jsonify({'status': 'error', 'message': 'Record not found'}), 404

        current_status = row['contacted']
        new_status = 0 if current_status == 1 else 1

        if form_type == 'contact':
            cursor.execute("UPDATE customers_contact SET contacted = %s WHERE id = %s", (new_status, id))
        else:
            cursor.execute("UPDATE customers_create SET contacted = %s WHERE id = %s", (new_status, id))

        conn.commit()

        # ส่ง event ไปยัง client ทุกคนให้รีเฟรช badge
        socketio.emit('update_badge')

        return jsonify({
            'status': 'success',
            'new_status': new_status
        })

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

    finally:
        conn.close()

@app.route('/notification_counts')
def notification_counts():
    conn = connect_to_db()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) AS total FROM customers_contact WHERE contacted = 0")
        unread_contacts = cursor.fetchone()['total']

        cursor.execute("SELECT COUNT(*) AS total FROM customers_create WHERE contacted = 0")
        unread_creates = cursor.fetchone()['total']

        return jsonify({
            'unread_contacts': unread_contacts,
            'unread_creates': unread_creates
        })

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

    finally:
        conn.close()

@app.route('/admin/form/<path:section>') 
def load_form(section):
    try:
        # สำหรับ add_form
        if section == 'add_route' or section == 'add_chinaroute':
            return render_template('add_route.html')

        elif section == 'add_jointours':
            return render_template('add_jointours.html')

        elif section == 'add_blog':
            return render_template('add_blog.html')

        # สำหรับ edit_blog
        elif section.startswith('edit_blog/'):
            blog_id = int(section.split('/')[1])
            conn = connect_to_db()
            blog_data = None
            if conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT * FROM blog WHERE id = %s", (blog_id,))
                    blog_data = cursor.fetchone()
                conn.close()

            if blog_data is None:
                return 'ไม่พบข้อมูล Blog', 404

            return render_template('edit_blog.html', blog=blog_data, blog_id=blog_id)

        # สำหรับ edit_jointours
        elif section.startswith('edit_jointours/'):
            packagestourjoin_id = int(section.split('/')[1])
            conn = connect_to_db()
            packagestourjoin_data = None
            if conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT * FROM packagestourjoin WHERE id = %s", (packagestourjoin_id,))
                    packagestourjoin_data = cursor.fetchone()
                conn.close()

            if packagestourjoin_data is None:
                return 'ไม่พบข้อมูล Join Tours', 404

            return render_template('edit_jointours.html', packagestourjoin_id=packagestourjoin_id, tour=packagestourjoin_data)

        # สำหรับ edit_chinaroute
        elif section.startswith('edit_route/'):
            chinaroute_id = int(section.split('/')[1])
            conn = connect_to_db()
            route_data = None
            if conn:
                with conn.cursor(pymysql.cursors.DictCursor) as cursor:
                    cursor.execute("SELECT * FROM route WHERE id = %s", (chinaroute_id,))
                    route_data = cursor.fetchone()
                conn.close()

            if route_data is None:
                return 'ไม่พบข้อมูล China Route', 404

            # ส่ง route และ chinaroute เพื่อรองรับการเรียกใช้งานทั้งสองชื่อใน template
            return render_template('edit_route.html', route=route_data, chinaroute=route_data, chinaroute_id=chinaroute_id)

        # ถ้าไม่พบ section ที่ระบุ
        return 'ไม่พบฟอร์ม', 404

    except Exception as e:
        # การจัดการข้อผิดพลาด
        print(f"Error occurred: {e}")
        return 'เกิดข้อผิดพลาดในการโหลดฟอร์ม', 500


@app.route('/add_route')
def add_route():
    return render_template('add_route.html')

@app.route('/submit_chinaroute', methods=['POST'])
def submit_chinaroute():
    conn = None
    try:
        # รับค่าจากฟอร์ม
        name = request.form.get('name', '')
        city = request.form.get('city', '')
        duration = request.form.get('duration', '')
        Category = request.form.get('Category', '')
        programcode = request.form.get('programcode', '')
        highlight_travel = request.form.get('highlight_travel', '')
        highlight_shop = request.form.get('highlight_shop', '')
        highlight_eat = request.form.get('highlight_eat', '')
        highlight_rest = request.form.get('highlight_rest', '')
        download_link = request.form.get('download_link', '')
        # ดึงชื่อผู้ใช้จาก session
        created_by = session['user']['fullName']

        # รับ header และรายละเอียด 15 ตัว
        headers = [request.form.get(f'headerdetailed_{i}', '') for i in range(1, 16)]
        details = [request.form.get(f'detailedinfo_{i}', '') for i in range(1, 16)]

        # รูปหลัก
        main_image = request.files.get('image_url')
        main_image_filename = ''
        if main_image and main_image.filename:
            filename = secure_filename(main_image.filename)
            main_image_path = os.path.join(app.config['UPLOAD_FOLDER_CHINAROUTE'], filename)
            main_image.save(main_image_path)
            main_image_filename = filename

        # รูปภาพย่อย 15 รูป
        picturename, headerpicture, photocredit = [], [], []
        for i in range(1, 16):
            img = request.files.get(f'picturename_{i}')
            img_filename = ''
            if img and img.filename:
                filename = secure_filename(img.filename)
                img_path = os.path.join(app.config['UPLOAD_FOLDER_CHINAROUTE_PHOTO'], filename)
                img.save(img_path)
                img_filename = filename
            picturename.append(img_filename)
            headerpicture.append(request.form.get(f'headerpicture_{i}', ''))
            photocredit.append(request.form.get(f'photocredit_{i}', ''))

        # บันทึกลงฐานข้อมูล
        conn = connect_to_db()
        with conn.cursor() as cursor:
            sql = """
            INSERT INTO route (
                name, city, duration, programcode, Category,
                highlight_travel, highlight_shop, highlight_eat, highlight_rest, image_url, download_link,
                headerdetailed_1, headerdetailed_2, headerdetailed_3, headerdetailed_4, headerdetailed_5,
                headerdetailed_6, headerdetailed_7, headerdetailed_8, headerdetailed_9, headerdetailed_10,
                headerdetailed_11, headerdetailed_12, headerdetailed_13, headerdetailed_14, headerdetailed_15,
                detailedinfo_1, detailedinfo_2, detailedinfo_3, detailedinfo_4, detailedinfo_5,
                detailedinfo_6, detailedinfo_7, detailedinfo_8, detailedinfo_9, detailedinfo_10,
                detailedinfo_11, detailedinfo_12, detailedinfo_13, detailedinfo_14, detailedinfo_15,
                picturename_1, picturename_2, picturename_3, picturename_4, picturename_5,
                picturename_6, picturename_7, picturename_8, picturename_9, picturename_10,
                picturename_11, picturename_12, picturename_13, picturename_14, picturename_15,
                headerpicture_1, headerpicture_2, headerpicture_3, headerpicture_4, headerpicture_5,
                headerpicture_6, headerpicture_7, headerpicture_8, headerpicture_9, headerpicture_10,
                headerpicture_11, headerpicture_12, headerpicture_13, headerpicture_14, headerpicture_15,
                photocredit_1, photocredit_2, photocredit_3, photocredit_4, photocredit_5,
                photocredit_6, photocredit_7, photocredit_8, photocredit_9, photocredit_10,
                photocredit_11, photocredit_12, photocredit_13, photocredit_14, photocredit_15,
                created_by
            ) VALUES (
                """ + ', '.join(['%s'] * 87) + """
            )
            """
            values = (
                name, city, duration, programcode, Category,
                highlight_travel, highlight_shop, highlight_eat, highlight_rest, main_image_filename, download_link,
                *headers, *details, *picturename, *headerpicture, *photocredit,
                created_by
            )
            cursor.execute(sql, values)
            conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error occurred: {e}")
    finally:
        if conn:
            conn.close()

    return redirect(url_for('admin', section='chinaroute'))

@app.route('/edit_chinaroute/<int:chinaroute_id>', methods=['GET'])
def edit_chinaroute(chinaroute_id):
    conn = connect_to_db()
    chinaroute = None
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM route WHERE id = %s", (chinaroute_id,))
            chinaroute = cursor.fetchone()
        conn.close()
    
    if chinaroute is None:
        return 'ไม่พบข้อมูล China Route', 404

    return render_template('edit_route.html', chinaroute=chinaroute)

@app.route('/update_chinaroute/<int:id>', methods=['POST'])
def update_chinaroute(id):
    conn = connect_to_db()
    try:
        name = request.form.get('name', '')
        city = request.form.get('city', '')
        duration = request.form.get('duration', '')
        Category = request.form.get('Category', '')
        programcode = request.form.get('programcode', '')
        highlight_travel = request.form.get('highlight_travel', '')
        highlight_shop = request.form.get('highlight_shop', '')
        highlight_eat = request.form.get('highlight_eat', '')
        highlight_rest = request.form.get('highlight_rest', '')
        download_link = request.form.get('download_link', '')

        # แก้เป็น 15 รายการ
        headers = [request.form.get(f'headerdetailed_{i}', '') for i in range(1, 16)]
        details = [request.form.get(f'detailedinfo_{i}', '') for i in range(1, 16)]

        # รูปภาพปก
        main_image = request.files.get('image_url')
        if main_image and main_image.filename:
            filename = secure_filename(main_image.filename)
            main_image_path = os.path.join(app.config['UPLOAD_FOLDER_CHINAROUTE'], filename)
            main_image.save(main_image_path)
            main_image_filename = filename
        else:
            main_image_filename = request.form.get('existing_image_url', '')

        # ภาพประกอบ
        picturename = []
        headerpicture = []
        photocredit = []

        for i in range(1, 16):
            img = request.files.get(f'picturename_{i}')
            if img and img.filename:
                filename = secure_filename(img.filename)
                img_path = os.path.join(app.config['UPLOAD_FOLDER_CHINAROUTE_PHOTO'], filename)
                img.save(img_path)
                img_filename = filename
            else:
                img_filename = request.form.get(f'existing_picturename_{i}', '')
            picturename.append(img_filename)
            headerpicture.append(request.form.get(f'headerpicture_{i}', ''))
            photocredit.append(request.form.get(f'photocredit_{i}', ''))

        # อัปเดตฐานข้อมูล
        with conn.cursor() as cursor:
            update_sql = """
                UPDATE route SET
                    name=%s, city=%s, duration=%s, programcode=%s, Category=%s,
                    highlight_travel=%s, highlight_shop=%s, highlight_eat=%s, highlight_rest=%s,
                    image_url=%s, download_link=%s,
            """ + \
            ', '.join([f'headerdetailed_{i}=%s' for i in range(1, 16)]) + ',' + \
            ', '.join([f'detailedinfo_{i}=%s' for i in range(1, 16)]) + ',' + \
            ', '.join([f'picturename_{i}=%s' for i in range(1, 16)]) + ',' + \
            ', '.join([f'headerpicture_{i}=%s' for i in range(1, 16)]) + ',' + \
            ', '.join([f'photocredit_{i}=%s' for i in range(1, 16)]) + \
            " WHERE id = %s"

            values = (
                name, city, duration, programcode, Category,
                highlight_travel, highlight_shop, highlight_eat, highlight_rest,
                main_image_filename, download_link,
                *headers, *details, *picturename, *headerpicture, *photocredit, id
            )
            cursor.execute(update_sql, values)
            conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"❌ Error updating chinaroute: {e}")
    finally:
        conn.close()

    return redirect(url_for('admin', section='chinaroute'))

@app.route('/delete_route/<int:id>')
def delete_route(id):
    conn = connect_to_db()
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM route WHERE id = %s", (id,))
            conn.commit()
        conn.close()
    return redirect(url_for('admin'))

@app.route('/add_blog')
def add_blog():
    return render_template('add_blog.html')

@app.route('/submit_blog', methods=['POST']) 
def submit_blog():
    if 'user' not in session:
        flash("กรุณาเข้าสู่ระบบก่อน", "danger")
        return redirect(url_for('login'))

    title = request.form['title']
    category = request.form['category']
    intro = request.form['intro']
    cover_image = request.files.get('cover_image')
    summamy = request.form['summamy']
    created_by = session['user']['fullName']
    cover_filename = ''

    if cover_image and allowed_file(cover_image.filename):
        filename = secure_filename(cover_image.filename)
        upload_path = app.config['UPLOAD_FOLDER_blogs']
        os.makedirs(upload_path, exist_ok=True)
        image_path = os.path.join(upload_path, filename)
        cover_image.save(image_path)
        cover_filename = filename

    # เก็บ sub details ทั้งหมด
    sub_titles = []
    sub_contents = []
    sub_images = []

    for i in range(1, 11):
        sub_title = request.form.get(f'sub_title_{i}', '')  # รับหัวข้อ
        sub_content = request.form.get(f'sub_content_{i}', '')  # รับเนื้อหา
        img = request.files.get(f'image_url_{i}')  # รับรูปภาพ

        sub_filename = ''
        if img and img.filename and allowed_file(img.filename):
            sub_filename = secure_filename(img.filename)
            detail_path = app.config['UPLOAD_FOLDER_blogs_INDETAIL']
            os.makedirs(detail_path, exist_ok=True)
            img.save(os.path.join(detail_path, sub_filename))

        sub_titles.append(sub_title)
        sub_contents.append(sub_content)
        sub_images.append(sub_filename or '')  # ถ้าไม่มีไฟล์ ก็ให้เป็นค่าว่าง

    # บันทึกลงฐานข้อมูล
    conn = connect_to_db()
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO blog (
                    title, category, intro, image_main,summamy,
                    sub_title_1, sub_content_1, image_url_1,
                    sub_title_2, sub_content_2, image_url_2,
                    sub_title_3, sub_content_3, image_url_3,
                    sub_title_4, sub_content_4, image_url_4,
                    sub_title_5, sub_content_5, image_url_5,
                    sub_title_6, sub_content_6, image_url_6,
                    sub_title_7, sub_content_7, image_url_7,
                    sub_title_8, sub_content_8, image_url_8,
                    sub_title_9, sub_content_9, image_url_9,
                    sub_title_10, sub_content_10, image_url_10,
                    created_by
                ) VALUES (%s, %s, %s, %s, %s, 
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s)
            """, (
                title, category, intro, cover_filename,summamy,
                *sum(zip(sub_titles, sub_contents, sub_images), ()),
                created_by
            ))
            conn.commit()
        conn.close()

    return redirect(url_for('admin', section='blog'))


@app.route('/edit_blog/<int:blog_id>')
def edit_blog(blog_id):
    conn = connect_to_db()
    blog = None
    if conn:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM blog WHERE id = %s", (blog_id,))
            blog = cursor.fetchone()
        conn.close()

    if not blog:
        return "ไม่พบข้อมูลบทความ", 404

    return render_template('edit_blog.html', blog=blog, blog_id=blog_id)

@app.route('/update_blog/<int:id>', methods=['POST'])
def update_blog(id):
    title = request.form['title']
    category = request.form['category']
    intro = request.form['intro']
    summamy = request.form.get('summamy', '')


    # การจัดการรูปภาพหลัก (cover image)
    cover_image = request.files.get('image')  # ใช้ชื่อที่ตรงกับ HTML (name="image")
    cover_filename = request.form.get('existing_cover')  # รับชื่อไฟล์เดิมจาก hidden input

    if cover_image and allowed_file(cover_image.filename):
        cover_filename = secure_filename(cover_image.filename)
        upload_path = app.config['UPLOAD_FOLDER_blogs']
        os.makedirs(upload_path, exist_ok=True)
        cover_image.save(os.path.join(upload_path, cover_filename))

    # การจัดการข้อมูลบทความย่อย (sub_title, sub_content, sub_image)
    sub_titles = []
    sub_contents = []
    sub_images = []

    for i in range(1, 11):
        sub_title = request.form.get(f'sub_title_{i}')  # ใช้ชื่อที่ตรงกับ HTML (name="sub_title_{i}")
        sub_content = request.form.get(f'sub_content_{i}')  # ใช้ชื่อที่ตรงกับ HTML (name="sub_content_{i}")
        existing_img = request.form.get(f'existing_img_{i}')  # รับชื่อไฟล์เดิม
        img = request.files.get(f'image_url_{i}')  # ใช้ชื่อที่ตรงกับ HTML (name="image_url_{i}")

        sub_filename = existing_img or ''  # ถ้าไม่มีการอัปโหลดใหม่ ใช้ชื่อเดิม
        if img and img.filename and allowed_file(img.filename):
            sub_filename = secure_filename(img.filename)
            detail_path = app.config['UPLOAD_FOLDER_blogs_INDETAIL']
            os.makedirs(detail_path, exist_ok=True)
            img.save(os.path.join(detail_path, sub_filename))

        sub_titles.append(sub_title or '')  # ถ้าไม่มีข้อมูล ใช้ค่าว่าง
        sub_contents.append(sub_content or '')  # ถ้าไม่มีข้อมูล ใช้ค่าว่าง
        sub_images.append(sub_filename)  # ถ้าไม่มีรูปใหม่ ให้เก็บชื่อเดิม

    # การอัปเดตข้อมูลในฐานข้อมูล
    conn = connect_to_db()
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                UPDATE blog SET
                    title=%s, category=%s, intro=%s, image_main=%s,summamy=%s,
                    sub_title_1=%s, sub_content_1=%s, image_url_1=%s,
                    sub_title_2=%s, sub_content_2=%s, image_url_2=%s,
                    sub_title_3=%s, sub_content_3=%s, image_url_3=%s,
                    sub_title_4=%s, sub_content_4=%s, image_url_4=%s,
                    sub_title_5=%s, sub_content_5=%s, image_url_5=%s,
                    sub_title_6=%s, sub_content_6=%s, image_url_6=%s,
                    sub_title_7=%s, sub_content_7=%s, image_url_7=%s,
                    sub_title_8=%s, sub_content_8=%s, image_url_8=%s,
                    sub_title_9=%s, sub_content_9=%s, image_url_9=%s,
                    sub_title_10=%s, sub_content_10=%s, image_url_10=%s
                WHERE id = %s
            """, (
                title, category, intro, cover_filename,summamy,
                *sum(zip(sub_titles, sub_contents, sub_images), ()),
                id
            ))
            conn.commit()
        conn.close()

    return redirect(url_for('admin', section='blog'))

@app.route('/delete_blog/<int:id>')
def delete_blog(id):
    conn = connect_to_db()
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT image_main FROM blog WHERE id = %s", (id,))
            row = cursor.fetchone()
            if row and row['image_main']:
                image_path = os.path.join(app.config['UPLOAD_FOLDER_blogs'], row['image_main'])
                if os.path.exists(image_path):
                    os.remove(image_path)

            cursor.execute("DELETE FROM blog WHERE id = %s", (id,))
            conn.commit()
        conn.close()
    return redirect(url_for('admin', section='blog'))

@app.route('/add_jointours')
def add_jointours():
    return render_template('add_jointours.html')


@app.route('/submit_jointours', methods=['POST'])
def submit_jointours():
    try:
        def safe_get(name):
            return (request.form.get(name) or '').strip()

        def clean_numeric(value):
            return value.strip() if value and value.strip() != '' else None

        # ❗ ไม่รวม month เพราะมาจาก checkbox
        required_fields = [
            'name', 'code', 'city', 'duration', 'airline',
            'highlight_travel', 'highlight_shop', 'highlight_eat',
            'highlight_rest', 'price', 'download_link'
        ]
        data = {field: safe_get(field) for field in required_fields}

        # ✅ เดือนแบบหลายค่า
        months_selected = request.form.getlist('month')
        data['month'] = ','.join(months_selected)

        # ✅ ตรวจเฉพาะ required fields
        if not all(data[field] for field in required_fields):
            print("❌ Missing required fields:", {k: v for k, v in data.items() if not v})
            return "Missing required fields", 400

        # ✅ จัดการภาพ
        cover_image = ''
        cover_image_file = request.files.get('image_url')
        if cover_image_file and allowed_file(cover_image_file.filename):
            filename = secure_filename(cover_image_file.filename)
            timestamp = int(time.time())
            filename = f"{timestamp}_{filename}"
            upload_path = app.config['UPLOAD_FOLDER_joinpackage']
            os.makedirs(upload_path, exist_ok=True)
            image_path = os.path.join(upload_path, filename)
            cover_image_file.save(image_path)
            cover_image = filename

        # ✅ ข้อมูลวันเดินทาง
        traveldates = [safe_get(f'traveldate_{i}') for i in range(1, 6)]
        pricepersons = [clean_numeric(request.form.get(f'priceperson_{i}')) for i in range(1, 6)]
        discountprices = [clean_numeric(request.form.get(f'discountprice_{i}')) for i in range(1, 6)]

        # ✅ ตารางมื้ออาหาร
        mealdates = [safe_get(f'mealdate_{i}') for i in range(1, 11)]
        mealstours = [safe_get(f'mealstour_{i}') for i in range(1, 11)]
        mealsbreakfasts = [safe_get(f'mealsbreakfast_{i}') for i in range(1, 11)]
        mealslunches = [safe_get(f'mealslunch_{i}') for i in range(1, 11)]
        mealsdinners = [safe_get(f'mealsdinner_{i}') for i in range(1, 11)]
        mealsaddresses = [safe_get(f'mealsaddress_{i}') for i in range(1, 11)]

        # ✅ รายละเอียดโปรแกรม
        headerdetaileds = [safe_get(f'headerdetailed_{i}') for i in range(1, 11)]
        detailedinfos = [safe_get(f'detailedinfo_{i}') for i in range(1, 11)]

        created_by = session['user']['fullName']

        conn = connect_to_db()
        if not conn:
            return "Database connection failed", 500

        with conn.cursor() as cursor:
            sql = f"""
                INSERT INTO packagestourjoin (
                    name, code, city, duration, airline, month,
                    highlight_travel, highlight_shop, highlight_eat,
                    highlight_rest, price, image_url, download_link,
                    {", ".join([f"traveldate_{i}" for i in range(1, 6)])},
                    {", ".join([f"priceperson_{i}" for i in range(1, 6)])},
                    {", ".join([f"discountprice_{i}" for i in range(1, 6)])},
                    {", ".join([f"mealdate_{i}" for i in range(1, 11)])},
                    {", ".join([f"mealstour_{i}" for i in range(1, 11)])},
                    {", ".join([f"mealsbreakfast_{i}" for i in range(1, 11)])},
                    {", ".join([f"mealslunch_{i}" for i in range(1, 11)])},
                    {", ".join([f"mealsdinner_{i}" for i in range(1, 11)])},
                    {", ".join([f"mealsaddress_{i}" for i in range(1, 11)])},
                    {", ".join([f"headerdetailed_{i}" for i in range(1, 11)])},
                    {", ".join([f"detailedinfo_{i}" for i in range(1, 11)])},
                    created_by
                ) VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s,
                    {", ".join(["%s"] * 5)},
                    {", ".join(["%s"] * 5)},
                    {", ".join(["%s"] * 5)},
                    {", ".join(["%s"] * 10)},
                    {", ".join(["%s"] * 10)},
                    {", ".join(["%s"] * 10)},
                    {", ".join(["%s"] * 10)},
                    {", ".join(["%s"] * 10)},
                    {", ".join(["%s"] * 10)},
                    {", ".join(["%s"] * 10)},
                    {", ".join(["%s"] * 10)},
                    %s
                )
            """
            values = (
                data['name'], data['code'], data['city'], data['duration'], data['airline'], data['month'],
                data['highlight_travel'], data['highlight_shop'], data['highlight_eat'],
                data['highlight_rest'], data['price'], cover_image, data['download_link'],
                *traveldates, *pricepersons, *discountprices,
                *mealdates, *mealstours,
                *mealsbreakfasts, *mealslunches, *mealsdinners, *mealsaddresses,
                *headerdetaileds, *detailedinfos,
                created_by
            )
            cursor.execute(sql, values)
            conn.commit()

    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        print(f"❌ Error occurred in submit_jointours: {e}")
        return "Internal server error", 500

    finally:
        if 'conn' in locals():
            conn.close()

    return redirect(url_for('admin', section='jointours'))

@app.route('/update_jointours/<int:tour_id>', methods=['POST'])
def update_jointours(tour_id):
    try:
        def clean_numeric(value):
            return value.strip() if value and value.strip() != '' else None

        # รับค่าจากฟอร์ม
        required_fields = [
            'name', 'code', 'city', 'duration', 'airline', 'month',
            'highlight_travel', 'highlight_shop', 'highlight_eat',
            'highlight_rest', 'price', 'download_link'
        ]
        data = {field: (request.form.get(field) or '').strip() for field in required_fields}

        # อัปโหลดภาพใหม่ถ้ามี
        cover_image = None
        cover_image_file = request.files.get('image_url')
        if cover_image_file and allowed_file(cover_image_file.filename):
            filename = secure_filename(cover_image_file.filename)
            timestamp = int(time.time())
            filename = f"{timestamp}_{filename}"
            upload_path = app.config['UPLOAD_FOLDER_joinpackage']
            os.makedirs(upload_path, exist_ok=True)
            image_path = os.path.join(upload_path, filename)
            cover_image_file.save(image_path)
            cover_image = filename

        # ข้อมูลตารางเดินทาง
        traveldates = [request.form.get(f'traveldate_{i}', '').strip() for i in range(1, 6)]
        pricepersons = [clean_numeric(request.form.get(f'priceperson_{i}', '')) for i in range(1, 6)]
        discountprices = [clean_numeric(request.form.get(f'discountprice_{i}', '')) for i in range(1, 6)]

        # ข้อมูลมื้ออาหาร
        mealdates = [request.form.get(f'mealdate_{i}', '').strip() for i in range(1, 11)]
        mealstours = [request.form.get(f'mealstour_{i}', '').strip() for i in range(1, 11)]
        mealsbreakfasts = [clean_numeric(request.form.get(f'mealsbreakfast_{i}', '')) for i in range(1, 11)]
        mealslunches = [clean_numeric(request.form.get(f'mealslunch_{i}', '')) for i in range(1, 11)]
        mealsdinners = [clean_numeric(request.form.get(f'mealsdinner_{i}', '')) for i in range(1, 11)]
        mealsaddresses = [request.form.get(f'mealsaddress_{i}', '').strip() for i in range(1, 11)]

        # ข้อมูลรายละเอียดโปรแกรม
        headerdetaileds = [request.form.get(f'headerdetailed_{i}', '').strip() for i in range(1, 11)]
        detailedinfos = [request.form.get(f'detailedinfo_{i}', '').strip() for i in range(1, 11)]

        conn = connect_to_db()
        if not conn:
            return "Database connection failed", 500

        with conn.cursor() as cursor:
            # สร้าง field และ value สำหรับอัปเดต
            fields = [
                "name", "code", "city", "duration", "airline", "month",
                "highlight_travel", "highlight_shop", "highlight_eat",
                "highlight_rest", "price", "download_link"
            ]
            values = [
                data['name'], data['code'], data['city'], data['duration'], data['airline'], data['month'],
                data['highlight_travel'], data['highlight_shop'], data['highlight_eat'],
                data['highlight_rest'], data['price'], data['download_link']
            ]

            if cover_image:
                fields.append("image_url")
                values.append(cover_image)

            # ตารางเดินทาง
            for i in range(1, 6):
                fields.extend([f"traveldate_{i}", f"priceperson_{i}", f"discountprice_{i}"])
                values.extend([traveldates[i-1], pricepersons[i-1], discountprices[i-1]])

            # มื้ออาหาร
            for i in range(1, 11):
                fields.extend([
                    f"mealdate_{i}", f"mealstour_{i}", f"mealsbreakfast_{i}",
                    f"mealslunch_{i}", f"mealsdinner_{i}", f"mealsaddress_{i}",
                    f"headerdetailed_{i}", f"detailedinfo_{i}"
                ])
                values.extend([
                    mealdates[i-1], mealstours[i-1], mealsbreakfasts[i-1],
                    mealslunches[i-1], mealsdinners[i-1], mealsaddresses[i-1],
                    headerdetaileds[i-1], detailedinfos[i-1]
                ])

            set_clause = ", ".join([f"{field} = %s" for field in fields])
            sql = f"UPDATE packagestourjoin SET {set_clause} WHERE id = %s"
            values.append(tour_id)

            cursor.execute(sql, values)
            conn.commit()

    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        print(f"❌ Error occurred in update_jointours: {e}")
        return "Internal server error", 500
    finally:
        if 'conn' in locals():
            conn.close()

    return redirect(url_for('admin', section='jointours'))

@app.route('/edit_jointours/<int:id>')
def edit_jointours(id):
    conn = connect_to_db()
    tour = None
    if conn:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM packagestourjoin WHERE id = %s", (id,))
            tour = cursor.fetchone()
        conn.close()
    return render_template('edit_jointours.html', tour=tour)


  
@app.route('/delete_jointours/<int:id>')
def delete_jointours(id):
    conn = connect_to_db()
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM packagestourjoin WHERE id = %s", (id,))
            conn.commit()
        conn.close()
    return redirect(url_for('admin', section='jointours'))

@app.route('/submit_customers_contact', methods=['POST'])
def submit_customers_contact_handler():
    try:
        # ✅ ตรวจสอบ CAPTCHA ก่อน
        recaptcha_response = request.form.get('g-recaptcha-response')
        secret_key = '6Ld1aGMrAAAAAF9-NKmSPXRcyN6FyH4kdH3TdaiS' 
        verify_url = 'https://www.google.com/recaptcha/api/siteverify'

        recaptcha_verify = requests.post(verify_url, data={
            'secret': secret_key,
            'response': recaptcha_response
        })

        result = recaptcha_verify.json()
        if not result.get('success'):
            return render_template('index.html', message="⚠️ กรุณายืนยันว่าไม่ใช่บอทก่อนส่งแบบฟอร์ม")

        # ✅ ดึงค่าจากฟอร์ม
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        city = request.form['city']
        members = request.form['members']
        date = request.form['date']
        days = request.form['days']
        budget = request.form['budget']
        details = request.form['details']

        # ✅ เชื่อมต่อฐานข้อมูลและบันทึกข้อมูล
        conn = connect_to_db()
        if conn:
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO customers_contact 
                    (name, phone, email, city, members, date, days, budget, details)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (name, phone, email, city, members, date, days, budget, details))
                conn.commit()
            conn.close()

            # ✅ แจ้ง admin ผ่าน socket
            socketio.emit('refresh_admin', {'message': 'ลูกค้าใหม่'}, namespace='/admin')

            return render_template('index.html', message="✅ ส่งข้อมูลเรียบร้อยแล้ว!")
        else:
            return render_template('index.html', message="❌ ไม่สามารถเชื่อมต่อฐานข้อมูลได้")

    except Exception as e:
        print("❌ Error:", e)
        return render_template('index.html', message="❌ เกิดข้อผิดพลาดในการส่งข้อมูล")

@app.route('/submit_customers_create', methods=['POST'])
def submit_customers_create():
    try:
        print("Form keys received:", request.form.keys())  # ✅ Debug

        destinations = request.form.getlist('destination[]')
        addon = request.form.getlist('addon[]')
        travel_date = request.form.get('travel_date', '')
        travel_days = request.form.get('travel_days', '')
        hotel_type = request.form.get('hotel_type', '')
        lifestyle = request.form.get('lifestyle', '')
        adults = request.form.get('adults', '')
        children = request.form.get('children', '')
        infants = request.form.get('infants', '')
        budget = request.form.get('budget', '')
        special_request = request.form.get('special_request', '')
        contact_name = request.form.get('contact_name', '')
        phone = request.form.get('phone', '')
        email = request.form.get('email', '')
        line_id = request.form.get('line_id', '')

        destinations_str = ', '.join(destinations)

        conn = connect_to_db()
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO customers_create (
                    destination, travel_date, travel_days, hotel_type, lifestyle, adults, children, infants,
                    budget, special_request, contact_name, phone, email, line_id, addon)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (destinations_str, travel_date, travel_days, hotel_type, lifestyle, adults, children, infants,
                  budget, special_request, contact_name, phone, email, line_id,addon))
            conn.commit()

        socketio.emit('refresh_admin', {'message': 'ลูกค้าออกแบบทริปใหม่'}, namespace='/admin')

        flash("✅ ส่งข้อมูลสำเร็จ! ขอบคุณที่ติดต่อเรา 🙏")
        return redirect(request.referrer or '/')

    except Exception as e:
        print("❌ Error submitting form:", e)
        flash("❌ เกิดข้อผิดพลาดในการส่งข้อมูล กรุณาลองใหม่อีกครั้ง")
        return redirect(request.referrer or '/')
    
@app.route('/Japan/<city_name>')
def show_country_page(city_name):
    city_map = {
        "Tokyo": (
        "โตเกียว",
        "Tokyo.jpg",
        "Tokyo_bg.jpg",
        "จุดหมายปลายทางที่ต้องไปให้ได้สักครั้ง",
        "ญี่ปุ่นเป็นประเทศที่เต็มไปด้วยเสน่ห์ไม่รู้จบ ไม่ว่าจะเป็นวัฒนธรรมอันลึกซึ้ง ธรรมชาติอันงดงาม อาหารระดับโลก หรือเมืองที่ผสมผสานระหว่างความทันสมัยและกลิ่นอายดั้งเดิมได้อย่างลงตัว ทุกฤดูกาลมีเสน่ห์เฉพาะตัว เช่น ซากุระผลิบานในฤดูใบไม้ผลิ สีสันสดใสของใบไม้เปลี่ยนสีในฤดูใบไม้ร่วง ฤดูร้อนที่เต็มไปด้วยเทศกาล และหิมะขาวบริสุทธิ์ในฤดูหนาว",
        "เที่ยวญี่ปุ่นกับ SiamSanta ให้ท่านสัมผัสประสบการณ์เหนือระดับ ด้วยแพ็กเกจเที่ยวส่วนตัวที่ปรับแต่งได้ตามใจ พร้อมไกด์มืออาชีพและบริการสุดพรีเมียม ให้ทุกการเดินทางสะดวกสบายและเต็มไปด้วยความประทับใจ"
        ),
        "Nikko": (
        "นิกโก้",
        "Nikko.jpg",
        "Nikko_bg.jpg",
        "เมืองมรดกโลกที่ผสานธรรมชาติและวัฒนธรรม",
        "นิกโก้ เมืองที่มีชื่อเสียงเรื่องวัดและศาลเจ้าที่ได้รับการขึ้นทะเบียนเป็นมรดกโลก เช่น ศาลเจ้าโทโชกุ และธรรมชาติอันเขียวขจีของอุทยานแห่งชาตินิกโก้ ที่งดงามตลอดปี น้ำตกเคะกงและทะเลสาบชูเซนจิ คืออีกหนึ่งความประทับใจที่ห้ามพลาด",
        "เที่ยวญี่ปุ่นกับ SiamSanta เราพร้อมพาคุณดื่มด่ำกับมนต์เสน่ห์ของนิกโก้ ทั้งวัฒนธรรม ประวัติศาสตร์ และธรรมชาติอันน่าทึ่ง ผ่านบริการส่วนตัวคุณภาพระดับพรีเมียม"
        ),
        "Hakuba": (
        "ฮาคุบะ",
        "Hakuba.jpg",
        "Hakuba_bg.jpg",
        "สวรรค์ของคนรักหิมะกลางหุบเขาแอลป์ญี่ปุ่น",
        "ฮาคุบะ เป็นจุดหมายปลายทางยอดนิยมสำหรับกิจกรรมฤดูหนาว โดยเฉพาะการเล่นสกีและสโนว์บอร์ด รายล้อมด้วยขุนเขาแอลป์ญี่ปุ่นอันสวยงาม บรรยากาศสงบเงียบ มีออนเซ็นให้แช่คลายความเหนื่อยล้า และเป็นหนึ่งในสถานที่ที่เคยจัดโอลิมปิกฤดูหนาว",
        "เที่ยวฮาคุบะกับ SiamSanta พาคุณสัมผัสประสบการณ์ฤดูหนาวในฝัน พร้อมดูแลทุกความต้องการตั้งแต่การเดินทาง ที่พัก อุปกรณ์ และโปรแกรมท่องเที่ยวแบบส่วนตัว"
        ),
        "Osaka": (
        "โอซาก้า",
        "Osaka.jpg",
        "Osaka_bg.jpg",
        "มหานครแห่งสีสัน อาหาร และวัฒนธรรมท้องถิ่น",
        "โอซาก้า เมืองที่มีชีวิตชีวาเต็มไปด้วยวัฒนธรรมและอาหารท้องถิ่นที่ขึ้นชื่อ เช่น ทาโกะยากิ โอโคโนมิยากิ มีแหล่งท่องเที่ยวหลากหลาย เช่น ปราสาทโอซาก้า ย่านช้อปปิ้งชินไซบาชิ และยูนิเวอร์แซล สตูดิโอส์ ญี่ปุ่น",
        "เที่ยวโอซาก้ากับ SiamSanta ให้คุณสนุกสนานอย่างเต็มที่กับเมืองที่เป็นกันเองที่สุดในญี่ปุ่น พร้อมการบริการที่ใส่ใจทุกขั้นตอนเพื่อให้การเดินทางของคุณราบรื่นและน่าจดจำ"
        ),
        "Hiroshima": (
        "ฮิโรชิมะ",
        "Hiroshima.jpg",
        "Hiroshima_bg.jpg",
        "ดินแดนแห่งประวัติศาสตร์และความหวัง",
        "ฮิโรชิมะ เมืองที่เปลี่ยนแปลงจากเหตุการณ์สำคัญทางประวัติศาสตร์ กลายเป็นเมืองแห่งสันติภาพ มีพิพิธภัณฑ์ระเบิดปรมาณู สวนอนุสรณ์ และศาลเจ้าอิตสึคุชิมะบนเกาะมิยาจิม่า หนึ่งในวิวที่งดงามที่สุดของญี่ปุ่น",
        "เที่ยวฮิโรชิมะกับ SiamSanta สัมผัสทั้งความรู้สึกทางประวัติศาสตร์ และความงดงามของธรรมชาติและวัฒนธรรมในแบบที่ลึกซึ้งไม่เหมือนใคร"
        ),
        "Shirakawa-go": (
        "ชิราคาวาโกะ",
        "Shirakawa-go.jpg",
        "Shirakawa-go_bg.jpg",
        "หมู่บ้านมรดกโลกกลางหุบเขาหิมะ",
        "ชิราคาวาโกะ หมู่บ้านสไตล์กัชโชทสึคุริที่สร้างจากไม้และมุงหลังคาฟางสูง มีชื่อเสียงจากบรรยากาศย้อนยุคและวิวหิมะในฤดูหนาวที่สวยดั่งเทพนิยาย ได้รับการขึ้นทะเบียนเป็นมรดกโลกโดยยูเนสโก",
        "เที่ยวชิราคาวาโกะกับ SiamSanta สัมผัสบรรยากาศสุดโรแมนติกกลางหุบเขา พร้อมทีมงานดูแลแบบส่วนตัวตลอดการเดินทาง"
        ),
        "Hokkaido": (
        "ฮอกไกโด",
        "Hokkaido.jpg",
        "Hokkaido_bg.jpg",
        "ดินแดนแห่งหิมะ สกีรีสอร์ท และธรรมชาติอันยิ่งใหญ่",
        "ฮอกไกโด ดินแดนทางตอนเหนือของญี่ปุ่นที่ขึ้นชื่อเรื่องหิมะขาวบริสุทธิ์ สกีรีสอร์ทระดับโลก ทุ่งดอกลาเวนเดอร์กว้างไกล และอาหารทะเลสดใหม่ เมืองซัปโปโร เมืองหลักของเกาะ เต็มไปด้วยเสน่ห์ของวัฒนธรรมและความสะดวกสบายทางเมืองใหญ่ ผสานกับความเป็นธรรมชาติอย่างลงตัว",
        "เที่ยวฮอกไกโดกับ SiamSanta พาคุณสัมผัสหิมะครั้งแรกในชีวิตหรือทุ่งลาเวนเดอร์ในฤดูร้อนอย่างประทับใจ ด้วยแพ็กเกจส่วนตัวที่ออกแบบเฉพาะคุณ พร้อมทีมงานมืออาชีพดูแลตลอดการเดินทาง"
        ),
        "Okinawa": (
        "โอกินาวา",
        "Okinawa.jpg",
        "Okinawa_bg.jpg",
        "สัมผัสความงามของทะเลใส วัฒนธรรมริวกิว และธรรมชาติอันสงบ",
        "โอกินาวา หมู่เกาะทางใต้ของญี่ปุ่นที่มีเอกลักษณ์เฉพาะตัว ด้วยวัฒนธรรมแบบริวกิว หาดทรายสีขาว น้ำทะเลใสราวคริสตัล และวิถีชีวิตที่ผ่อนคลาย สถานที่ท่องเที่ยวยอดนิยม เช่น เกาะมิยาโกะ เกาะอิชิงากิ และปราสาทชูริ เป็นมรดกโลก",
        "เที่ยวโอกินาวากับ SiamSanta ให้คุณได้พักผ่อนริมทะเลดั่งสวรรค์บนดิน พร้อมกิจกรรมดำน้ำ ดูปะการัง และสัมผัสวัฒนธรรมท้องถิ่นอย่างใกล้ชิด"
        ),
        "Universal": (
        "ยูนิเวอร์แซล",
        "Universal.jpg",
        "Universal_bg.jpg",
        "ดินแดนแห่งความสนุก และโลกแห่งจินตนาการไม่รู้จบ",
        "ยูนิเวอร์แซล สตูดิโอ ญี่ปุ่น (USJ) ที่โอซาก้า คือสวนสนุกระดับโลกที่คุณจะได้พบกับโซนยอดนิยม เช่น Harry Potter, Super Nintendo World, Minion Park และเครื่องเล่นสุดมันส์ในธีมภาพยนตร์ชื่อดัง",
        "เที่ยว Universal Studios Japan กับ SiamSanta ให้ทุกวัยได้สนุกเต็มที่กับประสบการณ์แสนพิเศษ บริการจองบัตรล่วงหน้า พร้อมทริปจัดเต็มทั่วโอซาก้าและคันไซ"
        ),
        "Nagoya": (
        "นาโกย่า",
        "Nagoya.jpg",
        "Nagoya_bg.jpg",
        "เมืองแห่งอุตสาหกรรม วัดวาอาราม และประวัติศาสตร์ซามูไร",
        "นาโกย่า เมืองใหญ่อันดับ 4 ของญี่ปุ่น ศูนย์กลางการผลิตรถยนต์ และวัฒนธรรมดั้งเดิมของซามูไร มีสถานที่สำคัญ เช่น ปราสาทนาโกย่า ศาลเจ้า Atsuta และพิพิธภัณฑ์ Toyota รวมถึงแหล่งช้อปปิ้งชื่อดังอย่าง Osu Shopping Street",
        "เที่ยวเมืองนาโกย่ากับ SiamSanta แบบส่วนตัว เจาะลึกทั้งประวัติศาสตร์และวิถีชีวิตท้องถิ่น พร้อมบริการพิเศษเพื่อให้คุณสะดวกสบายตลอดทริป"
        ),
        "Nara": (
        "นารา",
        "Nara.jpg",
        "Nara_bg.jpg",
        "ดินแดนแห่งกวาง วัดโบราณ และธรรมชาติสงบงาม",
        "นารา เมืองหลวงเก่าของญี่ปุ่น เต็มไปด้วยวัดและศาลเจ้าที่เป็นมรดกโลก เช่น วัดโทไดจิ ที่มีพระพุทธรูปทองสัมฤทธิ์ขนาดใหญ่ และสวนกวางนารา ที่มีกวางเดินเล่นอย่างอิสระเป็นสัญลักษณ์ของเมือง",
        "เที่ยวเมืองนารากับ SiamSanta แบบสโลว์ไลฟ์ ให้คุณได้สัมผัสความสงบแบบดั้งเดิมของญี่ปุ่น พร้อมบริการนำเที่ยวแบบส่วนตัวสุดพิเศษ"
        ),
        "Disneyland": (
        "ดิสนีย์แลนด์",
        "Disneyland.jpg",
        "Disneyland_bg.jpg",
        "ดินแดนแห่งความฝันและเวทมนตร์สำหรับทุกวัย",
        "โตเกียว ดิสนีย์แลนด์ และดิสนีย์ซี คือสวนสนุกยอดนิยมในญี่ปุ่นที่ให้ประสบการณ์เหนือจินตนาการ ด้วยเครื่องเล่น ธีมต่างๆ และขบวนพาเหรดอันอลังการ เหมาะกับทุกเพศทุกวัย โดยเฉพาะครอบครัวและคู่รัก",
        "เที่ยว Disneyland Tokyo กับ SiamSanta ให้คุณเข้าถึงทุกโซนสุดโปรดโดยไม่ต้องรอคิวยาว พร้อมบริการครบครันทั้งการเดินทางและตั๋วล่วงหน้า"
        ),
        "Fukuoka": (
        "ฟุกุโอกะ",
        "Fukuoka.jpg",
        "Fukuoka_bg.jpg",
        "ศูนย์กลางคิวชู เมืองน่าอยู่แห่งวัฒนธรรมและอาหาร",
        "ฟุกุโอกะ เมืองใหญ่ของภูมิภาคคิวชู มีทั้งความทันสมัยและความเป็นมิตรของคนท้องถิ่น ขึ้นชื่อเรื่องราเมงฮากาตะ ย่านช้อปปิ้ง Tenjin และธรรมชาติอย่างเกาะ Nokonoshima และศาลเจ้าดาไซฟุ",
        "เที่ยวฟุกุโอกะกับ SiamSanta ให้คุณเพลิดเพลินกับวัฒนธรรม อาหาร และธรรมชาติ ในแบบส่วนตัว พร้อมไกด์ท้องถิ่นดูแลคุณทุกวัน"
        ),
        "Kobe": (
        "โกเบ",
        "Kobe.jpg",
        "Kobe_bg.jpg",
        "เมืองท่าแสนโรแมนติก พร้อมเนื้อโกเบระดับโลก",
        "โกเบ เมืองท่าริมทะเลที่มีบรรยากาศโรแมนติก และผสมผสานวัฒนธรรมตะวันตกได้อย่างลงตัว จุดเด่นคือเนื้อโกเบชั้นเลิศ สะพาน Akashi Kaikyo ที่ยาวที่สุดในโลก และเมืองออนเซ็น Arima Onsen ที่ขึ้นชื่อ",
        "เที่ยวโกเบกับ SiamSanta ให้คุณได้ลิ้มรสเนื้อโกเบแท้ๆ พร้อมเพลิดเพลินกับวิวเมืองสุดโรแมนติกและทริปออนเซ็นสุดผ่อนคลาย"
        ),
        "Legoland": (
        "เลโกแลนด์",
        "Legoland.jpg",
        "Legoland_bg.jpg",
        "เปิดโลกแห่งจินตนาการที่ Legoland Japan ในเมืองนาโกย่า",
        "เลโกแลนด์ เจแปน (Legoland Japan) คือสวนสนุกสำหรับครอบครัวในเมืองนาโกย่า ที่เต็มไปด้วยสีสันและแรงบันดาลใจจากตัวต่อ LEGO มีโซนเครื่องเล่นมากมาย เช่น รถไฟเหาะจำลองแบบ LEGO, เมืองจำลอง Miniland ที่ใช้ LEGO สร้างสถานที่สำคัญของญี่ปุ่น และกิจกรรมการต่อเลโก้เชิงสร้างสรรค์ เหมาะสำหรับทั้งเด็กและผู้ใหญ่ที่หลงรักความคิดสร้างสรรค์",
        "เที่ยวเลโกแลนด์เจแปนกับ SiamSanta ให้คุณและครอบครัวได้สนุกสนานกับเครื่องเล่นหลากหลาย พร้อมแพ็กเกจที่รวมการเดินทาง ที่พัก และการอำนวยความสะดวกอย่างครบครัน มั่นใจได้ว่าทุกช่วงเวลาจะเต็มไปด้วยรอยยิ้มและความสุขสำหรับทุกคน"
        ),
        "Sendai": (
        "เซนได",
        "Sendai.jpg",
        "Sendai_bg.jpg",
        "สำรวจเมืองแห่งประวัติศาสตร์และธรรมชาติทางตอนเหนือของญี่ปุ่น",
        "เซนได เมืองเอกของภูมิภาคโทโฮคุ ขึ้นชื่อว่าเป็นเมืองแห่งต้นไม้ (City of Trees) มีทั้งแหล่งประวัติศาสตร์อย่าง ปราสาทเซนไดของท่านดาเตะ มาซามุเนะ, ศาลเจ้าโอะซากิ ฮาจิมังกู และความงดงามทางธรรมชาติอย่างช่องเขานารุโกะ น้ำตกอากิอุ และเทศกาลทานาบาตะอันโด่งดัง",
        "เที่ยวเซนไดกับ SiamSanta สัมผัสความสงบและวัฒนธรรมอันลึกซึ้งของเมืองนี้ผ่านบริการแบบส่วนตัว เราพร้อมจัดทริปที่รวมสถานที่ท่องเที่ยวชื่อดัง อาหารพื้นเมือง และที่พักคุณภาพ ให้ทุกก้าวเดินในโทโฮคุเต็มไปด้วยความอบอุ่นและน่าประทับใจ"
        ),
        "Kamikochi": (
        "คามิโกจิ",
        "Kamikochi.jpg",
        "Kamikochi_bg.jpg",
        "เส้นทางธรรมชาติบริสุทธิ์กลางหุบเขาแอลป์ญี่ปุ่น",
        "คามิโกจิ คืออุทยานธรรมชาติในจังหวัดนากาโนะ ที่ตั้งอยู่ในหุบเขาสูงของเทือกเขาแอลป์ญี่ปุ่น (Japanese Alps) โดดเด่นด้วยแม่น้ำอะซุสะใสสะอาด ทิวทัศน์ภูเขาโฮตากะ และป่าธรรมชาติที่อุดมสมบูรณ์ เป็นจุดหมายยอดนิยมของสายรักธรรมชาติ นักเดินป่า และผู้ที่ต้องการพักผ่อนท่ามกลางความเงียบสงบอย่างแท้จริง",
        "เที่ยวคามิโกจิกับ SiamSanta เราจัดทริปแบบธรรมชาติเต็มรูปแบบ ทั้งการเดินป่าเบาๆ เที่ยวชมวิวแม่น้ำและภูเขา พร้อมบริการที่พักสไตล์เรียวกังในธรรมชาติ และอาหารท้องถิ่นที่เรียบง่ายแต่น่าประทับใจ สำหรับผู้ที่มองหาความเรียบง่ายในความงาม"
        ),
        "Skiresort": (
        "สกีรีสอร์ท",
        "Skiresort.jpg",
        "Skiresort_bg.jpg",
        "สัมผัสประสบการณ์สกีระดับโลก ท่ามกลางหิมะขาวบริสุทธิ์ของญี่ปุ่น",
        "สกีรีสอร์ทในญี่ปุ่นเป็นหนึ่งในจุดหมายยอดนิยมของนักท่องเที่ยวจากทั่วโลก ด้วยหิมะที่ละเอียดนุ่มราวกับผงแป้ง (Japan Powder Snow) ซึ่งเป็นเอกลักษณ์เฉพาะในภูมิภาคฮอกไกโดและนากาโนะ นอกจากกิจกรรมสกีและสโนว์บอร์ดที่สนุกสุดมันส์ ยังมีกิจกรรมอื่น ๆ เช่น แช่ออนเซ็นกลางหิมะ เที่ยวชมหมู่บ้านหิมะ และสัมผัสวัฒนธรรมญี่ปุ่นในฤดูหนาวที่งดงามไม่เหมือนใคร",
        "เที่ยวสกีรีสอร์ทญี่ปุ่นกับ SiamSanta มอบบริการแบบส่วนตัวระดับพรีเมียม พร้อมทีมงานมืออาชีพดูแลคุณตลอดการเดินทาง ไม่ว่าจะเป็นการวางแผนกิจกรรม เล่นสกีแบบมือใหม่หรือมือโปร การจัดหาอุปกรณ์ การเดินทาง และที่พักใกล้ลานสกีชื่อดัง ให้คุณได้เพลิดเพลินกับฤดูหนาวอย่างเต็มที่และปลอดภัย"
        )
    }


    if city_name not in city_map:
        abort(404)

    city_th_name, img_filename, img_filename_bg, description0, description1, description2 = city_map[city_name]

    conn = connect_to_db()
    if conn is None:
        return "❌ Database connection failed", 500

    try:
        with conn.cursor(DictCursor) as cursor:
            # ✅ ดึงโปรแกรมที่ city มีชื่อเมืองเดียวกับใน URL (ภาษาไทย)
            query = """
                SELECT * FROM route
                WHERE city = %s
            """
            cursor.execute(query, (city_th_name,))
            all_routes = cursor.fetchall()

            # ✅ Pagination
            page = int(request.args.get('page', 1))
            per_page = 12
            total_routes = len(all_routes)
            total_pages = (total_routes + per_page - 1) // per_page
            start = (page - 1) * per_page
            end = start + per_page
            paginated_routes = all_routes[start:end]

        return render_template("Japan/Japan_template.html",
                               routes=paginated_routes,
                               city_name=city_name,
                               city_th_name=city_th_name,
                               img_filename=img_filename,
                               img_filename_bg=img_filename_bg,
                               description0=description0,
                               description1=description1,
                               description2=description2,
                               current_page=page,
                               total_pages=total_pages)
    finally:
        conn.close()
        
if __name__ == "__main__":
     app.run(host="0.0.0.0", port=5002)



