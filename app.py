from flask import Flask, request, render_template, redirect, url_for,session
import pymysql


app = Flask(__name__)
app.secret_key = "secret"
 

import pymysql

def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="e_commerce",
        cursorclass=pymysql.cursors.DictCursor
    )


  
print("Database connected successfully!")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/home')
def about():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('login'))
    return render_template('reg.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE name=%s AND password=%s", (username, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        if user:
            session['name'] = username
            return redirect(url_for('welcome',username=username))
        else:
           return "Invalid username or password!", "error"
        
    return render_template('login.html')

@app.route('/welcome')
def welcome():
    session_name = session.get('name')
    if session_name:
        return render_template('index1.html')
    else:
        return redirect(url_for('login'))
    
@app.route('/shop')
def shop_page():
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM shopping")
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('shop.html', products=products)

@app.route('/search')
def search():
    query = request.args.get('q', '')  
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    if query:  
        cursor.execute("select * from shopping where name like %s", ("%" + query + "%",))
        products = cursor.fetchall()
    else:
        products = []  

    cursor.close()
    conn.close()

    return render_template('search.html', products=products, query=query)



@app.route('/add_to_heart', methods=['POST'])
def add_to_heart():
    product_id = request.form.get('product_id')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
    "SELECT id, quantity FROM cartt WHERE product_id=%s",
    (product_id,)
)

    existing = cursor.fetchone()

    if not existing:
        cursor.execute(
            "INSERT INTO heart (product_id, quantity) VALUES (%s, %s)",
            (product_id, 1)
        )

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for('shop_page'))  # ✅ IMPORTANT

@app.route('/wishlist')
def wishlist():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            heart.id AS heart_id,
            shopping.id AS product_id,
            shopping.name,
            shopping.price,
            shopping.image,
            heart.quantity
        FROM heart
        JOIN shopping ON heart.product_id = shopping.id
    """)

    wishlist_items = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('heart.html', wishlist_items=wishlist_items)



@app.route('/remove_from_heart', methods=['POST'])
def remove_from_heart():
    heart_id = request.form.get('heart_id')
    if not heart_id:
        print("DEBUG remove_from_heart: request.form =", dict(request.form))
        return redirect(url_for('wishlist'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM heart WHERE id=%s", (heart_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('wishlist'))

@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if product already in cart
    cursor.execute(
        "SELECT id, quantity FROM cartt WHERE product_id=%s",
        (product_id,)
    )
    existing = cursor.fetchone()

    if existing:
        cursor.execute(
            "UPDATE cartt SET quantity=%s WHERE id=%s",
            (existing['quantity'] + 1, existing['id'])
        )
    else:
        cursor.execute(
            "INSERT INTO cartt (product_id, quantity) VALUES (%s, %s)",
            (product_id, 1)
        )

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for('shop_page'))



    


@app.route('/cart')
def cart():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            cartt.id AS cart_id,
            shopping.id AS product_id,
            shopping.name,
            shopping.price,
            shopping.image,
            cartt.quantity
        FROM cartt
        JOIN shopping ON cartt.product_id = shopping.id
    """)

    cart_items = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('cart.html', cart_items=cart_items)




@app.route('/remove_from_cart', methods=['POST'])
def remove_from_cart():
    cart_id = request.form.get('cart_id')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM cartt WHERE id=%s", (cart_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect(url_for('cart'))



@app.route('/buy_now', methods=['GET', 'POST'])
def buy_now():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        address = request.form.get('address')
        pincode = request.form.get('pincode')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO orders (product_id, quantity, status) VALUES (%s, %s, %s)",
                       (1, 1, 'Address Provided'))   
        order_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO customer_address (order_id, name, phone, address, pincode) VALUES (%s, %s, %s, %s, %s)",
            (order_id, name, phone, address, pincode)
        )
        conn.commit()
        cursor.close()
        conn.close()

  
        return redirect(url_for('payment', order_id=order_id))

    return render_template('adress.html')

@app.route('/payment/<int:order_id>', methods=['GET', 'POST'])
def payment(order_id):
    if request.method == 'POST':
        method = request.form.get('payment_method')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO payments (order_id, method, status) VALUES (%s, %s, %s)",
            (order_id, method, 'Pending')
        )
        conn.commit()
        cursor.close()
        conn.close()

        return render_template('order_succesful.html', method=method)

    return render_template('payment.html', order_id=order_id)


@app.route('/order_success/<int:product_id>')
def order_success(product_id):
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM shop WHERE id=%s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('order_succesful.html', product=product)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO contact_messages (name, email, message) VALUES (%s, %s, %s)",(name, email, message))
        conn.commit()
        cursor.close()
        conn.close()

        return render_template('contact_succesful.html', name=name)

    return render_template('contact.html')


if __name__ == '__main__':
    app.run(debug=True, port=3000)