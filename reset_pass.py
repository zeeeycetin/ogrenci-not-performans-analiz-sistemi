import sys, os
sys.path.insert(0, '.')
from dotenv import load_dotenv; load_dotenv()
from app.database.connection import get_db
from flask_bcrypt import generate_password_hash

db = get_db(os.getenv('MONGO_URI'), os.getenv('DB_NAME'))
new_hash = generate_password_hash('Test1234!').decode('utf-8')
res = db.users.update_one({'email': 'zeynep@uni.edu.tr'}, {'$set': {'password_hash': new_hash}})
print('Updated:', res.modified_count)
