import requests
import psycopg2
import os

CENTRAL_SERVER_URL = "http://central_server:5000/content"

def get_edge_db_connection():
    conn = psycopg2.connect(
        host=os.environ.get("PGHOST"),
        database=os.environ.get("POSTGRES_DB"),
        user=os.environ.get("POSTGRES_USER"),
        password=os.environ.get("POSTGRES_PASSWORD")
    )
    return conn

def run_sync():
    conn = get_edge_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, barkod, satilan_adet FROM satis_islemleri WHERE merkeze_gonderildi = FALSE;")
    pending_sales = cur.fetchall()

    if pending_sales:
        print(f"Merkeze gönderilecek {len(pending_sales)} adet bekleyen satış işlemi var.")
        sales_payload = [{"barkod": r[1], "satilan_adet": r[2]} for r in pending_sales]
        try:
            response = requests.post(f"{CENTRAL_SERVER_URL.replace('/content', '')}/sync/sales", json=sales_payload, timeout=5)
            response.raise_for_status()
            sent_ids = [r[0] for r in pending_sales]
            cur.execute("UPDATE satis_islemleri SET merkeze_gonderildi = TRUE WHERE id = ANY(%s)", (sent_ids,))
            conn.commit()
            print("Bekleyen satışlar merkeze başarıyla gönderildi.")
        except requests.exceptions.RequestException as e:
            print(f"Hata: Yerel satışlar merkeze gönderilemedi. Bağlantı sorunu olabilir: {e}")
    else:
        print("Merkeze gönderilecek yeni satış işlemi yok.")

    print("Merkez depodan güncel ürün listesi kontrol ediliyor...")
    try:
        response = requests.get(CENTRAL_SERVER_URL, timeout=5)
        response.raise_for_status()
        central_products = response.json()
        print(f"Merkezden {len(central_products)} adet ürün başarıyla alındı.")
        for product in central_products:
            cur.execute("""
                INSERT INTO products (barkod, urun_adi, fiyat, stok_adeti, last_updated)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (barkod) DO UPDATE SET
                    urun_adi = EXCLUDED.urun_adi,
                    fiyat = EXCLUDED.fiyat,
                    stok_adeti = EXCLUDED.stok_adeti,
                    last_updated = EXCLUDED.last_updated;
            """, (product['barkod'], product['urun_adi'], float(product['fiyat']), product['stok_adeti'], product['last_updated']))
        conn.commit()
        print("Market kasası ürün listesi başarıyla senkronize edildi.")
    except requests.exceptions.RequestException as e:
        print(f"Hata: Merkez depodan veri çekilemedi. Bağlantı sorunu olabilir: {e}")

    cur.close()
    conn.close()