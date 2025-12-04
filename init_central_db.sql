CREATE TABLE products (
    barkod VARCHAR(255) PRIMARY KEY,
    urun_adi VARCHAR(255) NOT NULL,
    fiyat DECIMAL(10, 2) NOT NULL,
    stok_adeti INT,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

INSERT INTO products (barkod, urun_adi, fiyat, stok_adeti) VALUES
('8690504021203', 'Süt 1L', 34.50, 150),
('8697428410011', 'Ekmek 250g', 10.00, 200),
('8690570018151', 'Beyaz Peynir 500g', 125.75, 80),
('8690624334057', 'Yumurta 15li', 72.00, 100);