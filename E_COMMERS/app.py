from flask import Flask, render_template, request, redirect, url_for, flash, session

# On Windows installing the native mysqlclient can be difficult. Use PyMySQL as
# a drop-in replacement for MySQLdb by calling install_as_MySQLdb before the
# flask_mysqldb import. If you have mysqlclient installed, this is harmless.
import pymysql
pymysql.install_as_MySQLdb()

from flask_mysqldb import MySQL
import MySQLdb.cursors
import os

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev_secret_key")

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''       # <- your MySQL password (e.g., root, 1234)
app.config['MYSQL_DB'] = 'ream-db'      # <- make sure this database exists in MySQL

mysql = MySQL(app)


def _detect_username_column():
    """Detect a username-like column name in the `users` table and cache it
    in app.config['USERS_USERNAME_COL']. This lets templates keep using
    the alias `username` even if the actual column is named differently.
    """
    if app.config.get('USERS_USERNAME_COL'):
        return app.config['USERS_USERNAME_COL']

    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA=%s AND TABLE_NAME='users'", (app.config['MYSQL_DB'],))
        cols = [r[0] for r in cur.fetchall()]
    except Exception as e:
        print('DB error detecting users columns:', e)
        cols = []

    candidates = ['username', 'user_name', 'name', 'login', 'user']
    for c in candidates:
        if c in cols:
            app.config['USERS_USERNAME_COL'] = c
            return c

    # fallback: choose the first VARCHAR/TEXT-like column other than id/email/created_at
    for c in cols:
        if c.lower() not in ('id', 'email', 'created_at'):
            app.config['USERS_USERNAME_COL'] = c
            return c

    app.config['USERS_USERNAME_COL'] = None
    return None


@app.route('/')
def home():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM login WHERE username = %s AND password = %s', (username, password))
        user = cursor.fetchone()

        if user:
            session['login'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/index')
def index():
    # allow access if a regular user or an admin is logged in
    if 'login' in session or 'admin' in session:
        # load products from database for the products grid; fall back to empty list on error
        products = []
        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT id, name, price, image, icon, description FROM products ORDER BY id DESC LIMIT 24")
            products = cursor.fetchall()
        except Exception:
            products = []

        return render_template('index.html', username=session.get('login'), admin_user=session.get('admin_user'), products=products)
    else:
        flash('You must be logged in to view this page.', 'warning')
        return redirect(url_for('login'))

@app.route('/logout')
def logout():
    if 'login' in session:
        session.pop('login', None)
        flash('You have been logged out successfully.', 'success')
    return redirect(url_for('login'))


# --- Admin login/logout routes ------------------------------------------------
@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    """Simple admin login. Credentials are read from environment variables
    ADMIN_USER and ADMIN_PASS; defaults used if not set. This is intentionally
    lightweight for local testing — replace with a secure auth mechanism for
    production.
    """
    if request.method == 'POST':
        admin_user = request.form.get('admin_username')
        admin_pass = request.form.get('admin_password')

        expected_user = os.getenv('ADMIN_USER', 'admin')
        expected_pass = os.getenv('ADMIN_PASS', 'admin123')

        if admin_user == expected_user and admin_pass == expected_pass:
            session['admin'] = True
            session['admin_user'] = admin_user
            flash('Admin login successful.', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials.', 'danger')
            # Send user back to the admin login on failure so they can retry
            return redirect(url_for('admin_login'))

    # If GET, show a simple page that can be used if user navigates directly.
    return render_template('admin_login.html')


@app.route('/admin-logout')
def admin_logout():
    if 'admin' in session:
        session.pop('admin', None)
        session.pop('admin_user', None)
        flash('Admin has been logged out.', 'success')
    return redirect(url_for('index'))



# Admin dashboard and actions
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin' not in session:
        flash('Admin access required.', 'warning')
        return redirect(url_for('admin_login'))

    # fetch users and messages for admin overview
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    try:
        # Use the 'name' column from our current table structure
        cursor.execute("SELECT id, name AS username, password, price FROM users ORDER BY id DESC")
        users = cursor.fetchall()
    except Exception as e:
        print('DB error fetching users:', e)
        users = []

    try:
        # Use LEFT JOIN with the 'name' column
        cursor.execute("SELECT messages.id, users.name AS username, messages.message, messages.created_at FROM messages LEFT JOIN users ON messages.user_id = users.id ORDER BY messages.created_at DESC")
        messages = cursor.fetchall()
    except Exception as e:
        print('DB error fetching messages:', e)
        messages = []

    # also load products for management
    products = []
    try:
        cursor.execute("SELECT id, name, price, image, icon, description FROM products ORDER BY id DESC")
        products = cursor.fetchall()
    except Exception:
        products = []

    return render_template('admin_dashboard.html', users=users, messages=messages, products=products, admin_user=session.get('admin_user'))


@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
def admin_delete_user(user_id):
    if 'admin' not in session:
        flash('Admin access required.', 'warning')
        return redirect(url_for('admin_login'))

    cursor = mysql.connection.cursor()
    try:
        # delete user messages first (if any) for FK constraints
        cursor.execute('DELETE FROM messages WHERE user_id = %s', (user_id,))
        cursor.execute('DELETE FROM users WHERE id = %s', (user_id,))
        mysql.connection.commit()
        flash('User deleted.', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash('Error deleting user: {}'.format(e), 'danger')

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/delete_message/<int:msg_id>', methods=['POST'])
def admin_delete_message(msg_id):
    if 'admin' not in session:
        flash('Admin access required.', 'warning')
        return redirect(url_for('admin_login'))

    cursor = mysql.connection.cursor()
    try:
        cursor.execute('DELETE FROM messages WHERE id = %s', (msg_id,))
        mysql.connection.commit()
        flash('Message deleted.', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash('Error deleting message: {}'.format(e), 'danger')

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/add_product', methods=['POST'])
def admin_add_product():
    if 'admin' not in session:
        flash('Admin access required.', 'warning')
        return redirect(url_for('admin_login'))

    name = request.form.get('name')
    price = request.form.get('price') or 0
    image = request.form.get('image')
    icon = request.form.get('icon')
    description = request.form.get('description')

    cursor = mysql.connection.cursor()
    try:
        cursor.execute('INSERT INTO products (name, price, image, icon, description) VALUES (%s, %s, %s, %s, %s)',
                       (name, price, image, icon, description))
        mysql.connection.commit()
        flash('Product added.', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash('Error adding product: {}'.format(e), 'danger')

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/delete_product/<int:product_id>', methods=['POST'])
def admin_delete_product(product_id):
    if 'admin' not in session:
        flash('Admin access required.', 'warning')
        return redirect(url_for('admin_login'))

    cursor = mysql.connection.cursor()
    try:
        cursor.execute('DELETE FROM products WHERE id = %s', (product_id,))
        mysql.connection.commit()
        flash('Product deleted.', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash('Error deleting product: {}'.format(e), 'danger')

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/add_user', methods=['POST'])
def admin_add_user():
    if 'admin' not in session:
        flash('Admin access required.', 'warning')
        return redirect(url_for('admin_login'))

    username = request.form.get('username')
    email = request.form.get('email')
    if not username:
        flash('Username is required to add a user.', 'danger')
        return redirect(url_for('admin_dashboard'))

    # adapt to the actual username column name if it differs
    uname_col = _detect_username_column()
    cursor = mysql.connection.cursor()
    try:
        if uname_col:
            sql = f"INSERT INTO users ({uname_col}, email) VALUES (%s, %s)"
            cursor.execute(sql, (username, email))
        else:
            # fallback: try inserting only email if no clear username column
            cursor.execute('INSERT INTO users (email) VALUES (%s)', (email,))
        mysql.connection.commit()
        flash('User added.', 'success')
    except Exception as e:
        mysql.connection.rollback()
        print('DB error adding user:', e)
        flash('Error adding user: {}'.format(e), 'danger')

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/add_message', methods=['POST'])
def admin_add_message():
    if 'admin' not in session:
        flash('Admin access required.', 'warning')
        return redirect(url_for('admin_login'))

    user_id = request.form.get('user_id')
    message = request.form.get('message')
    if not user_id or not message:
        flash('User and message are required.', 'danger')
        return redirect(url_for('admin_dashboard'))

    cursor = mysql.connection.cursor()
    try:
        cursor.execute('INSERT INTO messages (user_id, message) VALUES (%s, %s)', (user_id, message))
        mysql.connection.commit()
        flash('Message added.', 'success')
    except Exception as e:
        mysql.connection.rollback()
        print('DB error adding message:', e)
        flash('Error adding message: {}'.format(e), 'danger')

    return redirect(url_for('admin_dashboard'))


@app.route('/users')
def get_users():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    uname_col = _detect_username_column()
    try:
        if uname_col:
            cursor.execute(f"SELECT id, {uname_col} AS username FROM users")  # Only id and username for security
        else:
            cursor.execute("SELECT id FROM users")
        users = cursor.fetchall()
    except Exception as e:
        print('DB error in get_users:', e)
        users = []
    return render_template('users.html', users=users)



@app.route('/send_message', methods=['GET', 'POST'])
def send_message():
    # Ensure the same session key used elsewhere ('login') is checked here
    if 'login' not in session:
        flash("Please login first.", "warning")
        return redirect(url_for('login'))

    if request.method == 'POST':
        message = request.form.get('message')
        # Use a DictCursor to read the user id; adapt to actual username column
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        uname_col = _detect_username_column()
        try:
            if uname_col:
                cursor.execute(f"SELECT id FROM users WHERE {uname_col}=%s", (session['login'],))
            else:
                cursor.execute("SELECT id FROM users WHERE email=%s", (session['login'],))
            user = cursor.fetchone()
        except Exception as e:
            print('DB error finding user id for send_message:', e)
            user = None
        if user:
            user_id = user.get('id')
            try:
                ins = mysql.connection.cursor()
                ins.execute("INSERT INTO messages (user_id, message) VALUES (%s, %s)", (user_id, message))
                mysql.connection.commit()
                flash("Message sent!", "success")
            except Exception as e:
                mysql.connection.rollback()
                flash(f"Error sending message: {e}", "danger")
        else:
            flash("Unable to find your user record.", "danger")

        # After posting, return to the main index where messages/forms live
        return redirect(url_for('index'))

    # If GET, redirect to index (the message form is on the index page)
    return redirect(url_for('index'))






if __name__ == '__main__':
    app.run(debug=True)