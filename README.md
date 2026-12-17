# Lost & Found System — Docker

خدمتان: `backend` (Python + SQLite) و `frontend` (Nginx). الداتابيز محفوظة في Volume اسمه `db_data`.

## التشغيل
```bash
docker compose up --build
```
افتح: **http://localhost:8080**

| الصفحة | الرابط |
|---|---|
| الرئيسية + تسجيل الدخول | `/` |
| الإبلاغ عن مفقود | `/lost.html` |
| الإبلاغ عن موجود | `/found.html` |
| البحث | `/search.html` |
| المستخدمون | `/user-management.html` |

حسابات تجريبية (كلمة السر `123456`): `lubna@example.com` (Admin) و `ahmed@example.com` (Student).

## التشغيل من جهاز ثاني على نفس الشبكة
شغّل المشروع على جهاز واحد، ومن الجهاز الثاني افتح `http://<IP الجهاز الأول>:8080`.
أو على الجهاز الثاني: `git clone` ثم نفس أمر `docker compose up --build`.

## إثبات بقاء البيانات بعد إعادة التشغيل
1. افتح `/lost.html` وسجّل غرض جديد، ثم تأكد أنه ظهر في `/search.html`.
2. `docker compose down` ثم `docker compose up` (أو `docker compose restart`).
3. افتح `/search.html`: الغرض لسا موجود، لأن الداتابيز في Volume.

لمسح البيانات فعلاً: `docker compose down -v`

## الملفات
| الملف | الوظيفة |
|---|---|
| `backend/Dockerfile` | بناء Image للـ API (Python) |
| `frontend/Dockerfile` | بناء Image لـ Nginx مع صفحات HTML |
| `frontend/nginx/default.conf` | يقدّم الصفحات ويحوّل `/api` للـ backend |
| `compose.yaml` | تشغيل الخدمتين + البورتات + الـ Volume |
| `backend/db.py` | إنشاء الجداول وبيانات تجريبية |
| `backend/server.py` | API: items / users / register / login |
