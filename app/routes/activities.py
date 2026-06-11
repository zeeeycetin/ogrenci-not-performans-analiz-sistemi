from flask import Blueprint, render_template, session, redirect, url_for, request, flash, current_app
from bson import ObjectId
from datetime import datetime
from app.utils.auth import login_required, teacher_required
from app.utils.helpers import serialize_doc
from app.models.activity import Activity

activities_bp = Blueprint("activities", __name__)


# ── Öğrenci görünümü ────────────────────────────────────────
@activities_bp.route("/student", methods=["GET"])
@login_required
def student_activities():
    user = session.get("user", {})
    uid = ObjectId(user["id"])
    student = current_app.db.students.find_one({"user_id": uid})
    if not student:
        return redirect(url_for("dashboard.student_dashboard"))

    activities = serialize_doc(list(current_app.db.activities.find({"student_id": student["_id"]})))

    active_count = sum(1 for a in activities if a.get("is_active"))
    total_hours  = sum(a.get("weekly_hours", 0) for a in activities if a.get("is_active"))
    type_counts  = {}
    for a in activities:
        t = a.get("activity_type", "other")
        type_counts[t] = type_counts.get(t, 0) + 1

    return render_template(
        "activities/student.html",
        activities=activities,
        student=serialize_doc(student),
        active_count=active_count,
        total_hours=round(total_hours, 1),
        type_counts=type_counts,
        user=user,
    )


# ── Öğretmen görünümü ───────────────────────────────────────
@activities_bp.route("/manage", methods=["GET"])
@teacher_required
def manage_activities():
    user = session.get("user", {})
    uid  = ObjectId(user["id"])

    teacher = current_app.db.teachers.find_one({"user_id": uid})
    class_names = []
    if teacher:
        courses = list(current_app.db.courses.find({"teacher_id": teacher["_id"]}, {"class_name": 1}))
        class_names = list({c["class_name"] for c in courses if c.get("class_name")})

    # Seçili sınıf filtresi
    selected_class = request.args.get("class_name") or (class_names[0] if class_names else None)

    # O sınıftaki öğrenciler
    students = []
    if selected_class:
        students = serialize_doc(list(
            current_app.db.students.find({"class_name": selected_class}).sort("full_name", 1)
        ))

    # Aktiviteleri öğrenci bilgisiyle birleştir
    student_ids = [ObjectId(s["id"]) for s in students]
    pipeline = [
        {"$match": {"student_id": {"$in": student_ids}}},
        {"$lookup": {"from": "students", "localField": "student_id",
                     "foreignField": "_id", "as": "student_doc"}},
        {"$unwind": {"path": "$student_doc", "preserveNullAndEmptyArrays": True}},
        {"$sort": {"created_at": -1}},
    ]
    activities = serialize_doc(list(current_app.db.activities.aggregate(pipeline)))

    total_count  = len(activities)
    active_count = sum(1 for a in activities if a.get("is_active"))
    total_hours  = sum(a.get("weekly_hours", 0) for a in activities if a.get("is_active"))

    return render_template(
        "activities/teacher.html",
        activities=activities,
        students=students,
        class_names=class_names,
        selected_class=selected_class,
        total_count=total_count,
        active_count=active_count,
        total_hours=round(total_hours, 1),
        user=user,
    )


@activities_bp.route("/manage/add", methods=["POST"])
@teacher_required
def add_activity():
    f = request.form
    student_id_str = f.get("student_id", "").strip()
    activity_name  = f.get("activity_name", "").strip()
    activity_type  = f.get("activity_type", "other").strip()
    role           = f.get("role", "Üye").strip()
    weekly_hours   = float(f.get("weekly_hours") or 0)
    notes          = f.get("notes", "").strip()
    is_active      = f.get("is_active") == "1"
    start_date_str = f.get("start_date", "").strip()
    class_name     = f.get("class_name", "")

    if not student_id_str or not activity_name:
        flash("Öğrenci ve aktivite adı zorunludur.", "warning")
        return redirect(url_for("activities.manage_activities", class_name=class_name))

    try:
        student_oid = ObjectId(student_id_str)
    except Exception:
        flash("Geçersiz öğrenci seçimi.", "danger")
        return redirect(url_for("activities.manage_activities", class_name=class_name))

    start_date = None
    if start_date_str:
        try:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
        except ValueError:
            pass

    act = Activity(
        student_id=student_oid,
        activity_name=activity_name,
        activity_type=activity_type,
        role=role,
        start_date=start_date or datetime.utcnow(),
        is_active=is_active,
        weekly_hours=weekly_hours,
    )
    doc = act.to_dict()
    doc["notes"] = notes
    current_app.db.activities.insert_one(doc)

    flash(f'"{activity_name}" aktivitesi başarıyla eklendi.', "success")
    return redirect(url_for("activities.manage_activities", class_name=class_name))


@activities_bp.route("/manage/delete/<activity_id>", methods=["POST"])
@teacher_required
def delete_activity(activity_id: str):
    class_name = request.form.get("class_name", "")
    try:
        current_app.db.activities.delete_one({"_id": ObjectId(activity_id)})
        flash("Aktivite silindi.", "success")
    except Exception:
        flash("Silme işlemi başarısız.", "danger")
    return redirect(url_for("activities.manage_activities", class_name=class_name))
