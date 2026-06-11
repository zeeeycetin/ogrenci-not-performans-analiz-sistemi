import sys, os
sys.path.insert(0, '.')
from dotenv import load_dotenv; load_dotenv()
from app.database.connection import get_db
from flask_bcrypt import generate_password_hash

db = get_db(os.getenv('MONGO_URI'), os.getenv('DB_NAME'))

role_passwords = {
    'student': 'Ogrenci123',
    'teacher': 'Ogretmen123',
    'admin':   'Admin123',
}

total = 0
for role, password in role_passwords.items():
    hashed = generate_password_hash(password).decode('utf-8')
    res = db.users.update_many({'role': role}, {'$set': {'password_hash': hashed}})
    print(f"{role}: {res.modified_count} kullanici guncellendi ({password})")
    total += res.modified_count

print(f"\nToplam: {total} kullanici sifirlandi.")
