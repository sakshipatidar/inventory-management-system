from flask import Flask, render_template, request, redirect
import mysql.connector
from flask import session
import pandas as pd

app = Flask(__name__)

app.secret_key = 'secret123'

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Sakshi@1409",
    database="inventory_db"
)

cursor = db.cursor()

@app.route('/')
def index():
    if 'user' not in session:
        return redirect('/login')

    cursor = db.cursor()

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    cursor.execute("SELECT * FROM products WHERE quantity < 5")
    low_stock = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(quantity) FROM products")
    total_quantity = cursor.fetchone()[0]

    return render_template(
        'index.html',
        products=products,
        low_stock=low_stock,
        total_products=total_products,
        total_quantity=total_quantity
    )

@app.route('/export')
def export():
    cursor = db.cursor()
    cursor.execute("SELECT * FROM products")
    data = cursor.fetchall()

    df = pd.DataFrame(data, columns=['ID','Name','Price','Quantity'])
    df.to_excel('products.xlsx', index=False)

    return "Exported Successfully!"

@app.route('/add', methods=['POST'])
def add_product():

    name = request.form['name']
    price = request.form['price']
    quantity = request.form['quantity']

    sql = "INSERT INTO products (name,price,quantity) VALUES (%s,%s,%s)"
    cursor.execute(sql,(name,price,quantity))

    db.commit()

    return redirect('/')


@app.route('/sale', methods=['POST'])
def sale():

    product_id = request.form['product_id']
    quantity = int(request.form['quantity'])

    cursor.execute("SELECT quantity FROM products WHERE id=%s",(product_id,))
    stock = cursor.fetchone()[0]

    if stock >= quantity:

        cursor.execute(
            "INSERT INTO sales(product_id,quantity_sold) VALUES (%s,%s)",
            (product_id,quantity)
        )

        cursor.execute(
            "UPDATE products SET quantity=quantity-%s WHERE id=%s",
            (quantity,product_id)
        )

        db.commit()

    return redirect('/')

@app.route('/delete/<int:id>')
def delete_product(id):
    cursor = db.cursor()
    cursor.execute('DELETE FROM products WHERE id = ?', (id,))
    db.commit()

    return redirect('/')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    cursor = db.cursor()

    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        quantity = request.form['quantity']

        cursor.execute(
            'UPDATE products SET name=%s, price=%s, quantity=%s WHERE id=%s',
            (name, price, quantity, id)
        )
        db.commit()
        return redirect('/')

    cursor.execute('SELECT * FROM products WHERE id=%s', (id,))
    product = cursor.fetchone()

    return render_template('edit.html', product=product)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == 'admin':
            session['user'] = username
            return redirect('/')

    return render_template('login.html')


if __name__ == "__main__":
    app.run(debug=True)
    search = request.args.get('search')

    if search:
        cursor.execute(
            "SELECT * FROM products WHERE name LIKE ?",
            ('%' + search + '%',)
        )
    else:
        cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()