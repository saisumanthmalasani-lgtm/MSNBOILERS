from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('ledger.db')
    conn.row_factory = sqlite3.Row
    return conn


# Create Tables
conn = get_db()
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS customers(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    opening_balance REAL DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS bills(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    bill_date TEXT,
    weight REAL,
    rate REAL,
    bill_amount REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS collections(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    collection_date TEXT,
    phonepe REAL,
    cash REAL,
    total_collection REAL
)
""")

conn.commit()
conn.close()


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/customers')
def customers():

    conn = get_db()

    customers = conn.execute(
        "SELECT * FROM customers ORDER BY name"
    ).fetchall()

    conn.close()

    return render_template(
        'customers.html',
        customers=customers
    )


@app.route('/add_customer', methods=['POST'])
def add_customer():

    name = request.form['name']
    opening_balance = request.form['opening_balance']

    conn = get_db()

    conn.execute(
        """
        INSERT INTO customers
        (name, opening_balance)
        VALUES (?,?)
        """,
        (name, opening_balance)
    )

    conn.commit()
    conn.close()

    return redirect('/customers')


@app.route('/bills')
def bills():

    conn = get_db()

    customers = conn.execute(
        "SELECT * FROM customers ORDER BY name"
    ).fetchall()

    conn.close()

    return render_template(
        'bills.html',
        customers=customers
    )


@app.route('/save_bill', methods=['POST'])
def save_bill():

    customer_id = request.form['customer_id']
    bill_date = request.form['bill_date']

    weight = float(request.form['weight'])
    rate = float(request.form['rate'])

    bill_amount = weight * rate

    conn = get_db()

    conn.execute(
        """
        INSERT INTO bills
        (customer_id,bill_date,weight,rate,bill_amount)
        VALUES (?,?,?,?,?)
        """,
        (
            customer_id,
            bill_date,
            weight,
            rate,
            bill_amount
        )
    )

    conn.commit()
    conn.close()

    return redirect('/bills')
@app.route('/collections')
def collections():

    conn = get_db()

    customers = conn.execute(
        "SELECT * FROM customers ORDER BY name"
    ).fetchall()

    conn.close()

    return render_template(
        'collections.html',
        customers=customers
    )


@app.route('/save_collection', methods=['POST'])
def save_collection():

    customer_id = request.form['customer_id']
    collection_date = request.form['collection_date']

    phonepe = float(request.form['phonepe'] or 0)
    cash = float(request.form['cash'] or 0)

    total_collection = phonepe + cash

    conn = get_db()

    conn.execute(
        """
        INSERT INTO collections
        (
            customer_id,
            collection_date,
            phonepe,
            cash,
            total_collection
        )
        VALUES (?,?,?,?,?)
        """,
        (
            customer_id,
            collection_date,
            phonepe,
            cash,
            total_collection
        )
    )

    conn.commit()
    conn.close()

    return redirect('/collections')


@app.route('/ledger')
def ledger():

    search = request.args.get('customer')

    conn = get_db()

    customers = conn.execute(
        "SELECT * FROM customers ORDER BY name"
    ).fetchall()

    ledger_data = None

    if search:

        customer = conn.execute(
            """
            SELECT * FROM customers
            WHERE id=?
            """,
            (search,)
        ).fetchone()

        bills = conn.execute(
            """
            SELECT * FROM bills
            WHERE customer_id=?
            ORDER BY bill_date
            """,
            (search,)
        ).fetchall()

        collections_data = conn.execute(
            """
            SELECT * FROM collections
            WHERE customer_id=?
            ORDER BY collection_date
            """,
            (search,)
        ).fetchall()

        total_bills = conn.execute(
            """
            SELECT
            COALESCE(SUM(bill_amount),0)
            FROM bills
            WHERE customer_id=?
            """,
            (search,)
        ).fetchone()[0]

        total_collections = conn.execute(
            """
            SELECT
            COALESCE(SUM(total_collection),0)
            FROM collections
            WHERE customer_id=?
            """,
            (search,)
        ).fetchone()[0]

        pending_balance = (
            customer['opening_balance']
            + total_bills
            - total_collections
        )

        ledger_data = {
            'customer': customer,
            'bills': bills,
            'collections': collections_data,
            'total_bills': total_bills,
            'total_collections': total_collections,
            'pending_balance': pending_balance
        }

    conn.close()

    return render_template(
        'ledger.html',
        customers=customers,
        ledger=ledger_data
    )


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=True
    )

