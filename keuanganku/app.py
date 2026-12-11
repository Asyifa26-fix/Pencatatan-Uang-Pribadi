"""Titik masuk aplikasi. Jalankan dengan: python app.py"""
from keuanganku import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
