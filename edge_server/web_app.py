from flask import Flask, render_template, jsonify, request
import psycopg2
import os
import requests

app = Flask(__name__)
CENTRAL_SERVER_URL = "http://central_server:5000/content"

def get_edge_db_connection():
    conn = psycopg2.connect(
        host=os.environ.get("PGHOST"),
        database=os.environ.get("POSTGRES_DB"),
        user=os.environ.get("POSTGRES_USER"),
        password=os.environ.get("POSTGRES_PASSWORD")
    )
    return conn

def check_central_server_status():
    try:
        requests.get(CENTRAL_SERVER_URL, timeout=2)
        return True
    except requests.exceptions.RequestException:
        return False

@app.route('/')
def index():
    conn = get_edge_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT barkod, urun_adi, fiyat, stok_adeti FROM products ORDER BY urun_adi;')
    products = cur.fetchall()
    cur.close()
    conn.close()
    is_online = check_central_server_status()
    return render_template('index.html', products=products, is_online=is_online)

@app.route('/sell', methods=['POST'])
def sell_product():
    data = request.get_json()
    barkod, adet = data['barkod'], int(data.get('adet', 1))
    conn = get_edge_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE products SET stok_adeti = stok_adeti - %s WHERE barkod = %s", (adet, barkod))
    cur.execute("INSERT INTO satis_islemleri (barkod, satilan_adet) VALUES (%s, %s)", (barkod, adet))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"success": True, "message": f"Satış kaydedildi."})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002)