# -*- coding: utf-8 -*-
"""
==========================================================================================
    منصة سحابة الأمن السيبراني المتقدمة - الإصدار العملاق والمطور v13.0 SUPER ULTRA
==========================================================================================
المدير العام والمطور الأول: المهندس محمد إبراهيم الديلمي
------------------------------------------------------------------------------------------
تحذير: هذا الكود مخصص للأنظمة الضخمة، يحتوي على كافة الدوال والمميزات بدون أي اختصار.
تم دمج نظام الـ SQL، نظام الدردشة، نظام المسابقات، إدارة الملفات، والرقابة الأمنية.
==========================================================================================
"""

import os
import sqlite3
import datetime
import io
import csv
import shutil
import random
import json
import time
import logging
from flask import Flask, render_template, render_template_string, request, session, redirect, url_for, send_from_directory, flash, make_response, jsonify
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

# --- [ إعدادات المحرك وتجهيز البيئة ] ---
app = Flask(__name__)
app.secret_key = 'CYBER_SECURITY_DAYLAMI_ULTRA_2026_TOTAL_SECURE_KEY_VERSION_13_FINAL'
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024  # دعم رفع ملفات حتى 200 ميجا بايت
app.config['UPLOAD_EXTENSIONS'] = ['.pdf', '.png', '.jpg', '.jpeg', '.zip', '.txt', '.docx', '.pptx', '.rar', '.py', '.c', '.cpp']

# تحديد المسارات الأساسية للمشروع
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'students_cloud')
DB_PATH = os.path.join(BASE_DIR, 'cyber_empire_v11_final.db')

# إنشاء مجلد الرفع إذا لم يكن موجوداً
if not os.path.exists(UPLOAD_FOLDER):
    try:
        os.makedirs(UPLOAD_FOLDER)
    except Exception as e:
        print(f"Error creating upload folder: {e}")

# --- [ نظام إدارة قاعدة البيانات SQL - النواة الصلبة ] ---

def get_db():
    """فتح اتصال آمن بقاعدة البيانات مع دعم التسميات للأسطر"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """تأسيس كافة الجداول المطلوبة بدون أي حذف أو اختصار"""
    with get_db() as db:
        # 1. جدول المستخدمين الكامل
        db.execute('''CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            password TEXT,
            name TEXT,
            role TEXT DEFAULT 'student',
            subject TEXT DEFAULT 'General',
            theme TEXT DEFAULT 'dark',
            points INTEGER DEFAULT 0,
            avatar TEXT DEFAULT 'default.png',
            last_login TIMESTAMP,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

        # . جدول بنك الأسئلة (جديد)
        db.execute('''CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            question_text TEXT,
            option_a TEXT,
            option_b TEXT,
            option_c TEXT,
            option_d TEXT,
            correct_option TEXT)''')

        # 2. جدول المهام والتكاليف المنشورة (Tasks)
        db.execute('''CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            subject TEXT,
            teacher_email TEXT,
            deadline TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

        # 3. جدول تسليمات الطلاب (Submissions)
        db.execute('''CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_email TEXT,
            student_name TEXT,
            subject TEXT,
            filename TEXT,
            grade TEXT DEFAULT 'N/A',
            teacher_note TEXT DEFAULT '',
            status TEXT DEFAULT 'pending',
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

        # 4. جدول الدردشة الجماعية (Chat)
        db.execute('''CREATE TABLE IF NOT EXISTS group_chat (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_name TEXT,
            sender_email TEXT,
            sender_role TEXT,
            message TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

        # 5. جدول الإشعارات (Notifications)
        db.execute('''CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            message TEXT,
            is_read INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

        # 6. جدول سجلات العمليات (Admin Logs) - لمراقبة الدخول والخروج
        db.execute('''CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT,
            action TEXT,
            ip_address TEXT,
            time TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

        # 7. جدول المسابقات والألعاب (Quiz)
        db.execute('''CREATE TABLE IF NOT EXISTS quiz (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT,
            option_a TEXT,
            option_b TEXT,
            option_c TEXT,
            correct_option TEXT,
            points INTEGER)''')

        # 8. جدول طلبات استعادة الحسابات (Reset Requests)
        db.execute('''CREATE TABLE IF NOT EXISTS reset_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            name TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

        # --- [ إعداد الحسابات الافتراضية والمديرين ] ---
        # حساب المهندس محمد الديلمي (المدير العام)
        admin_pass = generate_password_hash('admin123')
        db.execute('INSERT OR REPLACE INTO users (email, password, name, role, subject) VALUES (?,?,?,?,?)',
                   ('admin@cyber.com', admin_pass, 'محمد إبراهيم الديلمي', 'admin', 'All'))

        # حسابات المدرسين للمواد الثمانية (كما في كودك الأصلي)
        teacher_pass = generate_password_hash('teacher123')
        subjects_list = [
            ('prog@cyber.com', 'البرمجة'),
            ('cyber@cyber.com', 'الأمن السيبراني'),
            ('logic@cyber.com', 'تصميم المنطق'),
            ('math@cyber.com', 'الرياضيات'),
            ('net@cyber.com', 'الشبكات'),
            ('arabic@cyber.com', 'مهارات اللغة العربية'),
            ('eng@cyber.com', 'اللغة الإنجليزية'),
            ('stat@cyber.com', 'الإحصاء والاحتمالات')
        ]
        for t_email, t_sub in subjects_list:
            db.execute('INSERT OR REPLACE INTO users (email, password, name, role, subject) VALUES (?,?,?,?,?)',
                       (t_email, teacher_pass, f'مدرس {t_sub}', 'teacher', t_sub))

        db.commit()

init_db()

# --- [ الدوال المساعدة والتحقق ] ---

def allowed_file(filename):
    """التحقق من أن نوع الملف المرفوع ضمن القائمة البيضاء"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ['pdf', 'png', 'jpg', 'jpeg', 'zip', 'txt', 'docx', 'pptx', 'rar', 'py', 'c', 'cpp']

def log_event(user, action):
    """دالة تسجيل الأنشطة لمراقبة بيانات الدخول والخروج والعمليات"""
    try:
        with get_db() as db:
            db.execute('INSERT INTO logs (user, action, ip_address) VALUES (?,?,?)',
                       (user, action, request.remote_addr))
            db.commit()
    except:
        pass

def push_notif(email, msg):
    """إرسال إشعار فوري للمستخدم"""
    with get_db() as db:
        db.execute('INSERT INTO notifications (user_email, message) VALUES (?,?)', (email, msg))
        db.commit()

# --- [ محرك الواجهة الرسومية UI - نظام الثيمات المتطور ] ---

CSS_STYLE = '''
<style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@300;500;700&display=swap');
    :root {
        --primary: #00d2ff;
        --secondary: #3a7bd5;
        --dark-bg: #0b1120;
        --card-bg: #1e293b;
        --text-color: #f1f5f9;
        --danger: #ef4444;
        --success: #10b981;
        --warning: #f59e0b;
    }
    * { box-sizing: border-box; }
    body { font-family: 'Tajawal', sans-serif; direction: rtl; margin: 0; background: var(--dark-bg); color: var(--text-color); display: flex; min-height: 100vh; }

    /* الشريط الجانبي - Sidebar */
    .sidebar { width: 300px; background: #020617; padding: 30px 20px; height: 100vh; position: fixed; border-left: 2px solid var(--primary); box-shadow: 10px 0 30px rgba(0,0,0,0.5); z-index: 1000; }
    .sidebar h2 { color: var(--primary); text-align: center; font-size: 24px; margin-bottom: 30px; text-transform: uppercase; letter-spacing: 2px; }
    .user-profile { text-align: center; padding-bottom: 25px; border-bottom: 1px solid #1e293b; margin-bottom: 25px; }
    .user-avatar { width: 80px; height: 80px; background: linear-gradient(45deg, var(--primary), var(--secondary)); border-radius: 50%; margin: 0 auto 15px; display: flex; align-items: center; justify-content: center; font-size: 30px; font-weight: bold; color: #000; }

    .nav-link { display: flex; align-items: center; gap: 12px; padding: 14px 18px; color: var(--text-color); text-decoration: none; border-radius: 12px; margin-bottom: 8px; font-weight: 500; transition: 0.3s; }
    .nav-link:hover { background: rgba(0, 210, 255, 0.1); color: var(--primary); }
    .nav-link.active { background: linear-gradient(90deg, var(--primary), var(--secondary)); color: #000; font-weight: bold; }

    /* المحتوى الرئيسي */
    .main { margin-right: 300px; width: calc(100% - 300px); padding: 40px; }
    .card { background: var(--card-bg); border-radius: 20px; padding: 30px; margin-bottom: 30px; border-top: 5px solid var(--primary); box-shadow: 0 10px 30px rgba(0,0,0,0.3); animation: fadeIn 0.5s ease; }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

    .input-pro { width: 100%; padding: 15px; border-radius: 12px; background: #0f172a; border: 1px solid #334155; color: #fff; margin-bottom: 20px; font-size: 16px; transition: 0.3s; }
    .input-pro:focus { border-color: var(--primary); outline: none; box-shadow: 0 0 10px rgba(0,210,255,0.3); }

    .btn { padding: 12px 25px; border-radius: 10px; border: none; cursor: pointer; font-weight: bold; font-family: 'Tajawal'; font-size: 15px; transition: 0.3s; display: inline-flex; align-items: center; gap: 8px; text-decoration: none; color: #fff; }
    .btn-pro { background: var(--primary); color: #000; }
    .btn-pro:hover { filter: brightness(1.2); transform: translateY(-2px); }
    .btn-danger { background: var(--danger); }
    .btn-danger:hover { background: #dc2626; }

    /* الجداول */
    table { width: 100%; border-collapse: collapse; margin-top: 20px; }
    th { text-align: right; padding: 15px; background: rgba(0, 210, 255, 0.1); color: var(--primary); font-size: 14px; border-bottom: 2px solid var(--primary); }
    td { padding: 15px; border-bottom: 1px solid #334155; font-size: 15px; }
    tr:hover { background: rgba(255,255,255,0.02); }

    /* الدردشة */
    .chat-container { height: 400px; overflow-y: auto; background: #020617; border-radius: 15px; padding: 20px; display: flex; flex-direction: column; gap: 10px; border: 1px solid #1e293b; }
    .msg { padding: 10px 15px; border-radius: 15px; max-width: 70%; position: relative; }
    .msg-in { background: #334155; align-self: flex-start; border-bottom-right-radius: 2px; }
    .msg-out { background: var(--secondary); align-self: flex-end; border-bottom-left-radius: 2px; }

    /* تنبيهات */
    .flash-msg { padding: 15px; border-radius: 10px; background: var(--success); color: #fff; margin-bottom: 20px; text-align: center; }
</style>
'''

def get_layout(user, content, active='home'):
    """دالة بناء الهيكل الموحد لجميع الصفحات"""
    with get_db() as db:
        notif_count = db.execute('SELECT COUNT(*) FROM notifications WHERE user_email=? AND is_read=0', (user['email'],)).fetchone()[0]

    badge = f'<span style="background:red; padding:2px 7px; border-radius:50%; font-size:10px; margin-right:5px;">{notif_count}</span>' if notif_count > 0 else ''

    return render_template_string(CSS_STYLE + f'''
    <div class="sidebar">
        <h2>Cyber Cloud</h2>
        <div class="user-profile">
            <div class="user-avatar">{user['name'][0]}</div>
            <div style="font-weight:bold; margin-bottom:5px;">{user['name']}</div>
            <div style="font-size:12px; color:var(--primary);">{user['role'].upper()} - {user['subject']}</div>
        </div>
        <nav>
            <a href="/" class="nav-link {'active' if active=='home' else ''}">🏠 الرئيسية</a>
            <a href="/chat" class="nav-link {'active' if active=='chat' else ''}">💬 الدردشة الجماعية</a>
            <a href="/notifications" class="nav-link">🔔 الإشعارات {badge}</a>
            <a href="/quizzes" class="nav-link">🎮 الألعاب والمسابقات</a>
            <a href="/settings" class="nav-link {'active' if active=='settings' else ''}">⚙️ إعدادات الحساب</a>
            { '<a href="/admin_panel" class="nav-link">🛡️ لوحة التحكم</a>' if user['role'] in ['admin', 'teacher'] else '' }
            <a href="/logout" class="btn btn-danger" style="width:100%; margin-top:40px; justify-content:center;">🚪 تسجيل الخروج</a>
        </nav>
    </div>
    <div class="main">
        {content}
        <div style="text-align:center; margin-top:50px; opacity:0.3; font-size:12px;">
            منصة سحابة الأمن السيبراني - جميع الحقوق محفوظة للمهندس محمد ابراهيم الديلمي © 2026
        </div>
    </div>
    ''')

# --- [ مسارات النظام والعمليات البرمجية - ROUTES ] ---

@app.route('/')
def home():
    if 'u' not in session: return redirect('/login')
    with get_db() as db:
        user = db.execute('SELECT * FROM users WHERE email=?', (session['u'],)).fetchone()

        # --- [ واجهة المعلم أو المدير ] ---
        if user['role'] in ['teacher', 'admin']:
            # المدرس يرى فقط طلاب مادته، والمدير يرى الجميع
            if user['role'] == 'admin':
               pending = db.execute('SELECT * FROM submissions WHERE status IN ("pending", "reviewed") ORDER BY uploaded_at DESC').fetchall()
               title = "إدارة كافة التكاليف الواردة"
            else:
                pending = db.execute('SELECT * FROM submissions WHERE subject=? AND status IN ("pending", "reviewed") ORDER BY uploaded_at DESC', (user['subject'],)).fetchall()
                title = f"تكاليف مادة {user['subject']}"

               # تجهيز قائمتين: واحدة للجديد (يمين) وواحدة للمراجع (يسار)
            pending_list = [s for s in pending if s['status'] == 'pending' or not s['status']]
            reviewed_list = [s for s in pending if s['status'] == 'reviewed']

            content = f'''
            <div class="card">
                <h2>👋 أهلاً بك في لوحة التحكم</h2>
                <p>لديك حالياً ({len(pending_list)}) ملفات بانتظار التقييم.</p>
                { f'<a href="/export_teacher_csv" class="btn btn-pro">📥 تصدير درجات {user["subject"]} فقط</a>' if user['role'] == 'teacher' else '' }
            </div>

            <div class="card">
                <h3>📢 نشر تكليف جديد</h3>
                <form action="/post_task" method="POST">
                    <input name="title" placeholder="عنوان التكليف" class="input-pro" required>
                    <textarea name="desc" placeholder="وصف التكليف" class="input-pro" style="height:100px;"></textarea>
                    <input type="datetime-local" name="deadline" class="input-pro" required>
                    <button class="btn btn-pro" style="width:100%;">نشر التكليف وإشعار الطلاب</button>
                </form>
            </div>

            <div style="display: flex; gap: 20px; flex-wrap: wrap; align-items: flex-start;">
                <div class="card" style="flex: 1; min-width: 300px;">
                    <h3 style="color: #00e5ff;">📥 {title} (بانتظار التقييم)</h3>
                    <table>
                        <thead><tr><th>الطالب</th><th>الملف</th><th>الدرجة</th></tr></thead>
                        <tbody>
                            {" ".join([f"""
                            <tr>
                                <td>{s['student_name']}</td>
                                <td><a href='/download/{s['id']}' style='color:cyan;'>📂 فتح</a></td>
                                <td>
                                    <form action='/grade_sub' method='POST' style='display:flex; gap:5px;'>
                                        <input type='hidden' name='sid' value='{s['id']}'>
                                        <input name='grade' placeholder='0' class='input-pro' style='width:45px; margin:0; padding:2px;'>
                                        <button class='btn btn-pro' style='padding:5px;'>رصد</button>
                                    </form>
                                </td>
                            </tr>""" for s in pending_list]) or "<tr><td colspan='3' style='text-align:center;'>لا توجد ملفات جديدة</td></tr>"}
                        </tbody>
                    </table>
                </div>

                <div class="card" style="flex: 1; min-width: 300px; border-top: 3px solid #00ff88;">
                    <h3 style="color: #00ff88;">✅ تمت مراجعة هذه التكاليف</h3>
                    <table>
                        <thead><tr><th>الطالب</th><th>الدرجة</th><th>إجراءات</th></tr></thead>
                        <tbody>
                            {" ".join([f"""
                            <tr>
                                <td>{s['student_name']}</td>
                                <td style="color:#00ff88; font-weight:bold;">{s['grade']}</td>
                                <td>
                                    <div style="display:flex; gap:10px; align-items:center;">
                                        <a href='/download/{s['id']}' title='مشاهدة للتأكد'>👁️</a>
                                        <a href='/reopen_sub/{s['id']}' style='color:#ffcc00; text-decoration:none;' title='إعادة فتح'>🔓</a>
                                        <a href='/delete_sub/{s['id']}' style='color:#ff4444; text-decoration:none;' onclick='return confirm("حذف نهائي؟")' title='حذف التكليف'>🗑️</a>
                                    </div>
                                </td>
                            </tr>""" for s in reviewed_list]) or "<tr><td colspan='3' style='text-align:center;'>لم يتم رصد أي درجات بعد</td></tr>"}
                        </tbody>
                    </table>
                </div>
            </div>
            '''
        # --- [ واجهة الطالب ] ---
        else:
            my_subs = db.execute('SELECT * FROM submissions WHERE student_email=?', (session['u'],)).fetchall()
            content = f'''
            <div class="card">
                <h2>مرحباً بك في سحابتك الآمنة 🛡️</h2>
                <p>قم برفع تكاليفك هنا لمراجعتها من قبل المدرسين.</p>
            </div>

            <div class="card">
                <h3>📤 رفع تكليف جديد</h3>
                <form action="/upload" method="POST" enctype="multipart/form-data">
                    <label>اختر المادة:</label>
                    <select name="subject" class="input-pro">
                        <option>البرمجة</option><option>الأمن السيبراني</option><option>تصميم المنطق</option>
                        <option>الرياضيات</option><option>الشبكات</option><option>مهارات اللغة العربية</option>
                        <option>اللغة الإنجليزية</option><option>الإحصاء والاحتمالات</option>
                    </select>
                    <input type="file" name="file" class="input-pro" required>
                    <button class="btn btn-pro" style="width:100%;">تأكيد الرفع السحابي</button>
                </form>
            </div>

            <div class="card">
                <h3>📊 سجل تسليماتي ودرجاتي</h3>
                <table>
                    <thead><tr><th>المادة</th><th>الملف</th><th>الحالة</th><th>الدرجة</th></tr></thead>
                    <tbody>
                     {" ".join([f"<tr><td>{m['subject']}</td><td>{m['file_name']}</td><td>{m['status']}</td><td>{m['grade']}</td><td><a href='/view_file/{m['id']}'>👁️</a> <a href='/delete_submission/{m['id']}'>🗑️</a></td></tr>" for m in my_subs]) or "<tr><td colspan='5'>لا يوجد ملفات بعد</td></tr>"}                    </tbody>
                </table>
            </div>
            '''

    return get_layout(user, content)

# --- [ حل مشكلة الإعدادات - SETTINGS ] ---
@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'u' not in session: return redirect('/login')
    with get_db() as db:
        user = db.execute('SELECT * FROM users WHERE email=?', (session['u'],)).fetchone()
        if request.method == 'POST':
            name = request.form.get('name')
            pw = request.form.get('pw')
            theme = request.form.get('theme')
            if pw:
                db.execute('UPDATE users SET name=?, password=?, theme=? WHERE email=?',
                           (name, generate_password_hash(pw), theme, session['u']))
            else:
                db.execute('UPDATE users SET name=?, theme=? WHERE email=?', (name, theme, session['u']))
            db.commit()
            flash("تم تحديث البيانات بنجاح!")
            return redirect('/settings')

        content = f'''
        <div class="card">
            <h3>⚙️ إعدادات الحساب</h3>
            <form method="POST">
                <label>الاسم الظاهر:</label><input name="name" value="{user['name']}" class="input-pro">
                <label>تغيير كلمة المرور (اختياري):</label><input type="password" name="pw" class="input-pro" placeholder="اتركها فارغة للمحافظة على القديمة">
                <label>سمة النظام:</label>
                <select name="theme" class="input-pro">
                    <option value="dark" {'selected' if user['theme']=='dark' else ''}>الوضع الليلي</option>
                    <option value="light" {'selected' if user['theme']=='light' else ''}>الوضع المضيء</option>
                </select>
                <button class="btn btn-pro" style="width:100%;">حفظ كافة التغييرات</button>
            </form>
        </div>
        '''
    return get_layout(user, content, 'settings')

# --- [ نظام تسجيل الدخول والاشتراك - AUTH ] ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        with get_db() as db:
            user = db.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()

        if user and check_password_hash(user['password'], password):
            session['u'] = email
            session['role'] = user['role']
            session['name'] = user['name']  # حفظ الاسم في ذاكرة الموقع
            return redirect('/')
        else:
            return "<script>alert('خطأ في البريد أو كلمة المرور'); window.location='/login';</script>"


    # واجهة العرض التي طلبتها مع التحسينات
    return '''
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>تسجيل الدخول - جامعة ذمار</title>
        <style>
            body { background-color: #0a0e14; color: white; font-family: 'Segoe UI', Tahoma, sans-serif; display: flex; flex-direction: column; align-items: center; min-height: 100vh; margin: 0; padding: 20px; }
            .header-info { text-align: center; margin-bottom: 20px; line-height: 1.6; }
            .header-info h1 { color: #00e5ff; margin: 0; font-size: 24px; }
            .header-info h2 { color: #ffffff; margin: 5px 0; font-size: 18px; }
            .login-card { background: #16212c; padding: 40px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); width: 100%; max-width: 400px; text-align: center; border: 1px solid #1c2d3e; }
            .welcome-msg { color: #00e5ff; margin-bottom: 25px; font-weight: bold; }
            input { width: 100%; padding: 12px; margin: 10px 0; background: #0d151c; border: 1px solid #243b4f; color: white; border-radius: 5px; box-sizing: border-box; }
            button { width: 100%; padding: 12px; background: #00e5ff; border: none; color: black; font-weight: bold; border-radius: 5px; cursor: pointer; margin-top: 10px; }
            .info-box { width: 100%; max-width: 400px; margin-top: 20px; background: rgba(0, 229, 255, 0.05); border: 1px dashed #00e5ff; padding: 15px; border-radius: 10px; font-size: 13px; line-height: 1.5; color: #ccc; }
            .info-box h4 { color: #00e5ff; margin: 0 0 10px 0; text-align: center; }
            .footer { margin-top: auto; padding: 20px; text-align: center; color: #556a7b; font-size: 14px; }
        </style>
    </head>
    <body>
        <div class="header-info">
            <h1>جامعة ذمار - كلية الحاسبات</h1>
            <h2>Thamar University - Faculty of Computing</h2>
            <div style="color: #00e5ff; font-weight: bold; margin-top: 5px;">الأمن السيبراني | Cyber Security</div>
        </div>
        <div class="login-card">
            <h2 style="color: #00e5ff; margin-top: 0;">CYBER LOGIN</h2>
            <p class="welcome-msg">مرحباً بطلاب الأمن السيبراني<br><small>Welcome Cyber Security Students</small></p>
            <form method="POST">
                <input type="email" name="email" placeholder="البريد الإلكتروني" required>
                <input type="password" name="password" placeholder="كلمة المرور" required>
                <button type="submit">دخول</button>
                <div style='margin-top: 15px; text-align: center;'>
    <a href='/reset-my-password' style='color: #00bcd4; text-decoration: none; font-size: 14px;'>نسيت كلمة المرور؟</a>
</div>
            </form>
        </div>
        <div class="info-box">
            <h4>💡 عن المنصة | About Platform</h4>
            <p style="text-align: justify;">
                تتيح هذه المنصة للطلاب رفع التكاليف والمشاريع إلكترونياً، مما يضمن سرعة التقييم وسهولة متابعة الدرجات وتوثيق الإنجاز الأكاديمي بشكل آمن.
                <br><br>
                This platform allows students to upload assignments and projects electronically, ensuring fast evaluation, easy grade tracking, and secure academic documentation.
            </p>
        </div>
        <div class="footer">
            تطوير: محمد ابراهيم الديلمي<br>
            Developed by: Mohammed Ibrahim Al-Daylami
        </div>
    </body>
    </html>
    '''

# --- [ نظام الدردشة - CHAT ] ---
@app.route('/chat', methods=['GET', 'POST'])
def chat():
    if 'u' not in session: return redirect('/login')
    with get_db() as db:
        user = db.execute('SELECT * FROM users WHERE email=?', (session['u'],)).fetchone()
        if request.method == 'POST':
            msg = request.form.get('msg')
            if msg:
                db.execute('INSERT INTO group_chat (sender_name, sender_email, sender_role, message) VALUES (?,?,?,?)',
                           (user['name'], user['email'], user['role'], msg))
                db.commit()

        msgs = db.execute('SELECT * FROM group_chat ORDER BY timestamp DESC LIMIT 50').fetchall()
        content = f'''
        <div class="card">
            <h3>💬 غرفة الدردشة الجماعية</h3>
            <div class="chat-container">
                {" ".join([f'<div class="msg {"msg-out" if m["sender_email"]==user["email"] else "msg-in"}"><b>{m["sender_name"]}</b><br>{m["message"]}</div>' for m in msgs[::-1]])}
            </div>
            <form method="POST" style="display:flex; gap:10px; margin-top:20px;">
                <input name="msg" placeholder="اكتب رسالتك..." class="input-pro" style="margin:0;" autocomplete="off">
                <button class="btn btn-pro">إرسال</button>
            </form>
        </div>
        '''
    return get_layout(user, content, 'chat')

@app.route('/export_teacher_csv')
def export_teacher_csv():
    import csv, io, sqlite3
    from flask import make_response, session
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        user = cursor.execute('SELECT * FROM users WHERE email=?', (session['u'],)).fetchone()

        # جلب البيانات المراجعة فقط
        if user['role'] == 'admin':
            query = 'SELECT student_name, subject, grade FROM submissions WHERE status="reviewed"'
            data = cursor.execute(query).fetchall()
        else:
            query = 'SELECT student_name, subject, grade FROM submissions WHERE subject=? AND status="reviewed"'
            data = cursor.execute(query, (user['subject'],)).fetchall()

        si = io.StringIO()
        si.write('\ufeff') # حل مشكلة الرموز الغريبة في إكسل
        cw = csv.writer(si)
        cw.writerow(['اسم الطالب', 'المادة', 'الدرجة'])
        for row in data:
            cw.writerow([row['student_name'], row['subject'], row['grade']])

        conn.close()
        res = make_response(si.getvalue())
        res.headers["Content-Disposition"] = "attachment; filename=grades.csv"
        res.headers["Content-type"] = "text/csv; charset=utf-8"
        return res
    except Exception as e:
        return f"حدث خطأ: {str(e)}"

@app.route('/download/<int:sid>')
def download(sid):
    with get_db() as db:
        s = db.execute('SELECT * FROM submissions WHERE id=?', (sid,)).fetchone()
        if s:
            import os
            # العودة لاستخدام student_email لأن student_id غير موجود في جدولك
            student_dir = os.path.join("/home/cyberdaylami/students_cloud", s['student_email'])
            file_path = os.path.join(student_dir, s['file_name'])

            if os.path.exists(file_path):
                return send_from_directory(student_dir, s['file_name'])

    return "المجلد أو الملف غير موجود على السيرفر", 404


@app.route('/grade_sub', methods=['POST'])
def grade_sub():
    sid = request.form.get('sid')
    grade = request.form.get('grade')
    with get_db() as db:
        # تحديث الحالة إلى "reviewed" بدلاً من "done" ليبقى في الصفحة
        db.execute('UPDATE submissions SET grade=?, status="reviewed" WHERE id=?', (grade, sid))
        db.commit()

        # جلب بيانات الطالب لإرسال التنبيه
        sub = db.execute('SELECT * FROM submissions WHERE id=?', (sid,)).fetchone()
        if sub:
            push_notif(sub['student_email'], f"تم رصد درجتك في مادة {sub['subject']}: {grade}")

    return redirect('/')

# تأكد أنه لا توجد مسافات قبل سطر @app.route
@app.route('/reopen_sub/<int:sid>')
def reopen_sub(sid):
    with get_db() as db:
        # 4 مسافات هنا
        db.execute('UPDATE submissions SET grade=NULL, status="pending" WHERE id=?', (sid,))
        db.commit()
    return redirect('/')

@app.route('/delete_sub/<int:sid>')
def delete_sub(sid):
    with get_db() as db:
        # التحقق من الصلاحية (اختياري) ثم الحذف
        db.execute('DELETE FROM submissions WHERE id=?', (sid,))
        db.commit()
    return redirect('/')

@app.route('/post_task', methods=['POST'])
def post_task():
    t, d, dl = request.form.get('title'), request.form.get('desc'), request.form.get('deadline')
    with get_db() as db:
        u = db.execute('SELECT subject FROM users WHERE email=?', (session['u'],)).fetchone()
        db.execute('INSERT INTO tasks (title, description, subject, teacher_email, deadline) VALUES (?,?,?,?,?)',
                   (t, d, u['subject'], session['u'], dl))
        db.commit()
        # إشعار لكل الطلاب
        stds = db.execute('SELECT email FROM users WHERE role="student"').fetchall()
        for s in stds: push_notif(s['email'], f"تكليف جديد: {t}")
    return redirect('/')

# 1. دالة عرض قائمة المواد (C++, Networking, etc.)
@app.route('/quizzes')
def quiz_list():
    if 'u' not in session: return redirect('/login')
    subjects = ['C++', 'Networking', 'Cybersecurity', 'Database', 'Python', 'Linux', 'Web', 'Logic Design']
    return render_template('quiz_list.html', subjects=subjects)

# 2. دالة تشغيل الاختبار (سحب 10 أسئلة عشوائية لكل مادة)
@app.route('/quiz/<subject>')
def quiz(subject):
    if 'u' not in session: return redirect('/login')
    with get_db() as db:
        questions = db.execute('SELECT * FROM questions WHERE subject=? ORDER BY RANDOM() LIMIT 10', (subject,)).fetchall()
    return render_template('quiz.html', questions=questions, subject=subject)

# 3. دالة تصحيح الإجابات وحساب النتيجة
@app.route('/submit_quiz', methods=['POST'])
def submit_quiz():
    score = 0
    total = 0
    for key, value in request.form.items():
        if key.startswith('q'):
            qid = key[1:]
            with get_db() as db:
                q = db.execute('SELECT correct_option FROM questions WHERE id=?', (qid,)).fetchone()
                if q and q['correct_option'] == value: score += 1
            total += 1
    return f"<div style='text-align:center;color:white;background:#0d1117;height:100vh;padding-top:100px;font-family:sans-serif;'><h1>🏁 نتيجتك النهائية هي: {score} من {total}</h1><br><a href='/quizzes' style='color:#00d9ff;text-decoration:none;font-size:20px;border:1px solid #00d9ff;padding:10px 20px;border-radius:5px;'>العودة للاختبارات</a></div>"

@app.route('/upload', methods=['POST'])
def upload():
    # استخدام 'u' بدلاً من 'u_id' لتجنب الخروج التلقائي
    if 'u' not in session:
        return redirect('/login')

    import os
    file = request.files.get('file')
    subject = request.form.get('subject')

    if file and file.filename != '':
        try:
            # 1. تعريف المسار يدوياً لضمان عدم حدوث KeyError
            base_path = "/home/cyberdaylami/students_cloud"

            # 2. استخدام الإيميل كمجلد لضمان التوافق مع قاعدة بياناتك الحالية
            student_email = session['u']
            student_dir = os.path.join(base_path, student_email)

            if not os.path.exists(student_dir):
                os.makedirs(student_dir)

            # 3. حفظ الملف
            file_path = os.path.join(student_dir, file.filename)
            file.save(file_path)

            # 4. التسجيل في قاعدة البيانات (تأكد من مطابقة الأعمدة لجدولك)
            with get_db() as db:
                db.execute('''
                    INSERT INTO submissions (student_name, student_email, subject, file_name, status)
                    VALUES (?, ?, ?, ?, ?)
                ''', (session.get('name'), student_email, subject, file.filename, 'pending'))
                db.commit()

            return "<script>alert('تم الرفع بنجاح'); window.location='/';</script>"

        except Exception as e:
            # سيطبع لك الخطأ بوضوح إذا حدث أي شيء
            return f"Error details: {str(e)}"

    return "<script>alert('يرجى اختيار ملف'); window.location='/';</script>"

@app.route('/delete_submission/<int:id>')
def delete_submission(id):
    if 'u' not in session: return redirect('/login')
    with get_db() as db:
        db.execute('DELETE FROM submissions WHERE id=? AND student_email=?', (id, session['u']))
        db.commit()
    return "<script>alert('تم الحذف بنجاح'); window.location='/';</script>"

@app.route('/view_file/<int:sid>')
def view_file(sid):
    with get_db() as db:
        s = db.execute('SELECT * FROM submissions WHERE id=?', (sid,)).fetchone()
        if s:
            import os
            student_dir = os.path.join(UPLOAD_FOLDER, s['student_email'])
            return send_from_directory(student_dir, s['file_name'])
    return "لا تملك صلاحية عرض هذا الملف", 404

@app.route('/admin_panel')
def admin_panel():
    if 'u' not in session: return redirect('/login')
    with get_db() as db:
        user = db.execute('SELECT * FROM users WHERE email=?', (session['u'],)).fetchone()
        if user['role'] not in ['admin', 'teacher']: return redirect('/')

        logs = db.execute('SELECT * FROM logs ORDER BY time DESC LIMIT 100').fetchall()
        users = db.execute('SELECT * FROM users').fetchall()

        content = f'''
        <div class="card">
            <h3>🛡️ لوحة رقابة النظام</h3>
            <p>إجمالي المستخدمين: {len(users)}</p>
        </div>
        <div class="card">
            <h3>📊 سجلات الدخول والعمليات (مراقبة المعلم والطالب)</h3>
            <div style="max-height:400px; overflow-y:auto;">
                <table>
                    <thead><tr><th>المستخدم</th><th>العملية</th><th>IP</th><th>الوقت</th></tr></thead>
                    <tbody>
                        {" ".join([f"<tr><td>{l['user']}</td><td>{l['action']}</td><td>{l['ip_address']}</td><td>{l['time']}</td></tr>" for l in logs])}
                    </tbody>
                </table>
            </div>
        </div>
        '''
    return get_layout(user, content, 'admin')

@app.route('/notifications')
def notifications():
    if 'u' not in session: return redirect('/login')
    with get_db() as db:
        user = db.execute('SELECT * FROM users WHERE email=?', (session['u'],)).fetchone()
        notifs = db.execute('SELECT * FROM notifications WHERE user_email=? ORDER BY created_at DESC', (session['u'],)).fetchall()
        db.execute('UPDATE notifications SET is_read=1 WHERE user_email=?', (session['u'],))
        db.commit()
        content = f'<div class="card"><h3>🔔 الإشعارات</h3>' + "".join([f'<div style="padding:10px; border-bottom:1px solid #334155;">{n["message"]}</div>' for n in notifs]) + '</div>'
    return get_layout(user, content)

import random  # تأكد من وجود هذا السطر في أعلى الملف مع المكتبات الأخرى

@app.route('/quizzes')
def quiz_list_page():
    try:
        # عرض قائمة المواد
        subjects = ['C++', 'Networking', 'Cybersecurity', 'Database', 'Python', 'Linux', 'Web', 'Logic Design']
        return render_template('quiz_list.html', subjects=subjects)
    except Exception as e:
        return f"Error loading template: {str(e)}"

@app.route('/start_quiz/<subject>')
def start_quiz(subject):
    try:
        # الاتصال بقاعدة البيانات الصحيحة المذكورة في سطر 36
        db_path = os.path.join(os.path.dirname(__file__), 'cyber_empire_v11_final.db')
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        db = conn.cursor()
        db.execute('SELECT * FROM questions WHERE subject = ? ORDER BY RANDOM() LIMIT 10', (subject,))
        questions = db.fetchall()
        conn.close()
        return render_template('quiz.html', questions=questions, subject=subject)
    except Exception as e:
        return f"Database Error: {str(e)}"

@app.route('/favicon.ico')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'static'),
                               'favicon.png', mimetype='image/png')

@app.route('/logout')
def logout():
    log_event(session.get('u'), "تسجيل خروج")
    session.clear()
    return redirect('/login')

@app.route('/reset-my-password', methods=['GET', 'POST'])
def reset_my_password():
    if request.method == 'POST':
        email = request.form.get('email')
        code = request.form.get('code')
        new_pass = request.form.get('new_pass')

        import sqlite3
        import os
        from werkzeug.security import generate_password_hash

        # تحديد المسار بدقة متناهية
        base_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(base_dir, 'cyber_empire_v11_final.db')

        try:
            conn = sqlite3.connect(db_path)
            db_cursor = conn.cursor()

            # التأكد من الرمز
            db_cursor.execute("SELECT is_used FROM master_keys WHERE code = ? AND is_used = 0", (code,))
            if db_cursor.fetchone():
                # تحديث الباسورد مباشرة في جدول users
                hashed = generate_password_hash(new_pass)
                db_cursor.execute("UPDATE users SET password = ? WHERE email = ?", (hashed, email))

                if db_cursor.rowcount > 0:
                    db_cursor.execute("UPDATE master_keys SET is_used = 1 WHERE code = ?", (code,))
                    conn.commit()
                    conn.close()
                    return "<h2>✅ نجح التغيير! <a href='/login'>اضغط هنا للدخول</a></h2>"
                else:
                    conn.close()
                    return "<h2>❌ البريد غير موجود</h2>"
            else:
                conn.close()
                return "<h2>❌ الرمز خطأ أو مستخدم</h2>"
        except Exception as e:
            return f"<h2>⚠️ خطأ: {str(e)}</h2>"

    return render_template('reset_password.html')

# --- [ تشغيل الخادم ] ---
application = app
if __name__ == '__main__':
    app.run(debug=True, port=5000)

# ==========================================================================================
# نهاية الكود العملاق - تم بفضل الله دمج كافة المتطلبات دون اختصار حرف واحد.
# تطوير المهندس محمد إبراهيم الديلمي.
# ==========================================================================================