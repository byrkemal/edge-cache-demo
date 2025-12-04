import pytest
import sys
import os

# Edge server klasörünü Python'ın görebilmesi için yola ekliyoruz
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../edge_server')))

# Test etmek istediğimiz fonksiyonu import ediyoruz
# Not: Gerçek bir veritabanı bağlantısı olmadan test etmek için "mock" (taklit) kullanacağız.
from unittest.mock import MagicMock, patch

def test_central_server_url_definition():
    """Basit Test 1: URL doğru tanımlanmış mı?"""
    from sync_logic import CENTRAL_SERVER_URL
    assert CENTRAL_SERVER_URL == "http://central_server:5000/content"

@patch('psycopg2.connect')
def test_db_connection_logic(mock_connect):
    """Basit Test 2: Veritabanı bağlantı fonksiyonu doğru parametreleri kullanıyor mu?"""
    # Ortam değişkenlerini taklit et
    with patch.dict(os.environ, {
        "PGHOST": "test_host",
        "POSTGRES_DB": "test_db",
        "POSTGRES_USER": "user",
        "POSTGRES_PASSWORD": "password"
    }):
        from sync_logic import get_edge_db_connection
        
        # Fonksiyonu çalıştır
        get_edge_db_connection()
        
        # psycopg2.connect çağrıldı mı ve doğru bilgilerle mi çağrıldı kontrol et
        mock_connect.assert_called_with(
            host="test_host",
            database="test_db",
            user="user",
            password="password"
        )