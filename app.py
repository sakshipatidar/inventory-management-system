from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Sakshi@1409",
    database="inventory_db"
)

cursor = db.cursor()

@app.route('/')
def index():
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    return render_template("index.html", products=products)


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


if __name__ == "__main__":
    app.run(debug=True)