import ssl
import logging
import certifi
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.server_api import ServerApi

logger = logging.getLogger(__name__)

_client: MongoClient = None
_db = None


# Python 3.14 + OpenSSL 3.2+ post-quantum key exchange (X25519MLKEM768)
# MongoDB Atlas TLS yığınıyla çakışıyor → TLS 1.2'ye kısıtla.
# ssl_context parametresi pymongo 4.x'te yok; client_options modülündeki
# get_ssl_context referansını patch'le (from ... import ile bağlandığı yeri değiştir).
try:
    import pymongo.ssl_support as _pss
    import pymongo.client_options as _pco

    _orig_get_ssl_context = _pss.get_ssl_context

    def _patched_get_ssl_context(*args, **kwargs):
        ctx = _orig_get_ssl_context(*args, **kwargs)
        try:
            ctx.maximum_version = ssl.TLSVersion.TLSv1_2
        except AttributeError:
            try:
                ctx.options |= ssl.OP_NO_TLSv1_3  # type: ignore[attr-defined]
            except AttributeError:
                pass
        try:
            ctx.set_ciphers("DEFAULT:@SECLEVEL=1")
        except Exception:
            pass
        return ctx

    _pss.get_ssl_context = _patched_get_ssl_context
    _pco.get_ssl_context = _patched_get_ssl_context
    logger.info("TLS patch uygulandı: maximum_version=TLSv1_2")
except Exception as _e:
    logger.warning(f"TLS patch uygulanamadı: {_e}")


def get_client(mongo_uri: str) -> MongoClient:
    global _client
    if _client is None:
        is_atlas = "mongodb+srv://" in mongo_uri or "mongodb.net" in mongo_uri
        kwargs = {
            "serverSelectionTimeoutMS": 10000,
            "connectTimeoutMS": 10000,
            "socketTimeoutMS": 20000,
        }
        if is_atlas:
            kwargs["server_api"] = ServerApi("1")
            kwargs["tls"] = True
            kwargs["tlsCAFile"] = certifi.where()
        _client = MongoClient(mongo_uri, **kwargs)
    return _client


def get_db(mongo_uri: str, db_name: str):
    global _db
    if _db is None:
        client = get_client(mongo_uri)
        _db = client[db_name]
    return _db


def ensure_indexes(db):
    """Index oluşturmayı ilk gerçek DB işleminden sonra çağır."""
    try:
        db.users.create_index([("email", ASCENDING)], unique=True)
        db.users.create_index([("username", ASCENDING)], unique=True)
        db.users.create_index([("role", ASCENDING)])
        db.students.create_index([("student_number", ASCENDING)], unique=True)
        db.students.create_index([("user_id", ASCENDING)])
        db.students.create_index([("class_name", ASCENDING)])
        db.teachers.create_index([("user_id", ASCENDING)], unique=True)
        db.teachers.create_index([("teacher_number", ASCENDING)], unique=True)
        db.courses.create_index([("course_code", ASCENDING)], unique=True)
        db.courses.create_index([("teacher_id", ASCENDING)])
        db.grades.create_index([("student_id", ASCENDING), ("course_id", ASCENDING)])
        db.grades.create_index([("student_id", ASCENDING)])
        db.grades.create_index([("course_id", ASCENDING)])
        db.attendance.create_index([("student_id", ASCENDING), ("course_id", ASCENDING), ("date", DESCENDING)])
        db.attendance.create_index([("student_id", ASCENDING)])
        db.activities.create_index([("student_id", ASCENDING)])
        db.recommendations.create_index([("student_id", ASCENDING), ("created_at", DESCENDING)])
        db.performance_analysis.create_index([("student_id", ASCENDING), ("analysis_date", DESCENDING)])
        db.login_logs.create_index([("user_id", ASCENDING), ("timestamp", DESCENDING)])
        logger.info("MongoDB indexleri hazır.")
    except Exception as e:
        logger.warning(f"Index oluşturulamadı: {e}")


def close_connection():
    global _client, _db
    if _client:
        _client.close()
        _client = None
        _db = None
