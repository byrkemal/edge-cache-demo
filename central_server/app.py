from flask import Flask, jsonify, request, render_template
import psycopg2
import os

app = Flask(__name__)


def get_db_connection():
    conn = psycopg2.connect(
        host=os.environ.get("PGHOST"),
        database=os.environ.get("POSTGRES_DB"),
        user=os.environ.get("POSTGRES_USER"),
        password=os.environ.get("POSTGRES_PASSWORD")
    )
    return conn

@app.route('/')
def index():
    """Merkez deponun HTML arayüzünü oluşturur."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT barkod, urun_adi, fiyat, stok_adeti FROM products ORDER BY urun_adi;')
    products = cur.fetchall()
    cur.close()
    conn.close()
    # Verileri "index.html" şablonuna gönderip sonucu döndür
    return render_template('index.html', products=products)

@app.route('/content')
def get_content():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT barkod, urun_adi, fiyat, stok_adeti, last_updated FROM products;')
    products = cur.fetchall()
    cur.close()
    conn.close()

    content_list = [
        {"barkod": r[0], "urun_adi": r[1], "fiyat": str(r[2]), "stok_adeti": r[3], "last_updated": str(r[4])}
        for r in products
    ]
    return jsonify(content_list)


@app.route('/sync/sales', methods=['POST'])
def sync_sales():
    sales_data = request.get_json()
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        for sale in sales_data:
            cur.execute(
                "UPDATE products SET stok_adeti = stok_adeti - %s WHERE barkod = %s",
                (sale['satilan_adet'], sale['barkod'])
            )
        conn.commit()
        message = {"success": True, "message": f"{len(sales_data)} adet satış raporu işlendi."}
        status_code = 200
    except Exception as e:
        conn.rollback()
        message = {"success": False, "message": f"Hata: {e}"}
        status_code = 500
    finally:
        cur.close()
        conn.close()
    return jsonify(message), status_code


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)