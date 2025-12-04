CREATE TABLE products (
    barkod VARCHAR(255) PRIMARY KEY,
    urun_adi VARCHAR(255) NOT NULL,
    fiyat DECIMAL(10, 2) NOT NULL,
    stok_adeti INT,
    last_updated TIMESTAMP WITH TIME ZONE
);

CREATE TABLE satis_islemleri (
    id SERIAL PRIMARY KEY,
    barkod VARCHAR(255) NOT NULL,
    satilan_adet INT NOT NULL,
    islem_zamani TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    merkeze_gonderildi BOOLEAN DEFAULT FALSE
);