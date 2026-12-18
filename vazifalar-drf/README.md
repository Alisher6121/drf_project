# ✅ Vazifalar doskasi — Django REST Framework loyihasi

> Jamoaviy loyihalar uchun kanban doska

REST API (Django REST Framework) va unga ulangan bir sahifali frontend'dan iborat o'quv loyihasi.
Frontend ma'lumotlarni API'dan `fetch()` orqali olib, brauzerning o'zida chizadi (client side rendering).

**Asosiy sahifalar:** `/` — sayt, `/api/` — API, `/api/docs/` — Swagger, `/api/redoc/` — Redoc, `/admin/` — admin panel.

## O'quv dasturi mavzulari loyihada

| Mavzu | Loyihada qayerda |
|---|---|
| Server side va client side rendering | `templates/index.html` + `static/js/app.js` — CSR; `/admin/` — SSR namunasi |
| MBni loyihalash | `tasks/models.py`: `Project` 1 → ∞ `Task` (ForeignKey), `Task.owner` → `User` |
| Loyiha va sozlamalar | `core/settings.py` — ilovalar, DRF, statik/media, xavfsizlik |
| Model, View, Serializer | `models.py`, `serializers.py` (`ModelSerializer`, validatsiya: `validate_due_date`), `views.py` (`ModelViewSet`) |
| Routerlar | `tasks/urls.py` — `DefaultRouter` |
| Autentifikatsiya | Session autentifikatsiya (cookie + CSRF): `POST /api/auth/login/`, `POST /api/auth/logout/` |
| Ruxsatlar | `tasks/permissions.py` — `IsOwnerOrReadOnly` — ko'rish hammaga, o'zgartirish faqat egasiga |
| Filtrlash, qidiruv, tartiblash | `DjangoFilterBackend` (`project`, `priority`, `status`), `SearchFilter` (`?search=`); tartiblash: `?ordering=-priority` |
| Pagination va throttling | `PageNumberPagination` — `?page=2`; throttling: mehmon 100/min, foydalanuvchi 500/min |
| Statik fayllar | `static/` (CSS, JS) → `collectstatic` → WhiteNoise orqali beriladi |
| Qo'shimcha amal (`@action`) | `POST /api/tasks/<id>/complete/` |
| API testlari | `tasks/tests.py` — 12 ta test (`APITestCase`) |
| Hujjatlashtirish | `drf-spectacular`: `/api/docs/` (Swagger), `/api/redoc/` (Redoc), `/api/schema/` |
| API xavfsizligi | `SECRET_KEY`/`DEBUG`/`ALLOWED_HOSTS` muhit o'zgaruvchilarida, HTTPS cookie, CSRF, parol validatsiyasi, throttling |
| Deploy | `render.yaml`, `build.sh`, `gunicorn`, `WhiteNoise` |

## Ma'lumotlar bazasi

```
Project                     Task
┌──────────────┐            ┌──────────────────────────┐
│ id           │ 1        ∞ │ id                       │
│ name         │────────────│ project_id (FK)          │
└──────────────┘            │ title, ...               │
                            │ owner_id (FK → User)     │
                            └──────────────────────────┘
```

**Task** modelining maydonlari:

| Maydon | Turi | Ma'nosi |
|---|---|---|
| `project` | ForeignKey → `Project` | Loyiha |
| `title` | CharField | Vazifa |
| `description` | TextField | Izoh |
| `priority` | CharField (choices) | Muhimlik |
| `status` | CharField (choices) | Holat |
| `due_date` | DateField | Muddat |
| `owner` | ForeignKey → `User` | Qo'shgan foydalanuvchi |
| `created` | DateTimeField | Qo'shilgan vaqti |

## Loyiha tuzilmasi

```
vazifalar-drf/
├── manage.py
├── requirements.txt       # kerakli kutubxonalar
├── build.sh, render.yaml  # hostingga joylash sozlamalari
├── .env.example           # muhit o'zgaruvchilari namunasi
├── core/
│   ├── settings.py        # sozlamalar
│   └── urls.py            # asosiy URL'lar, Swagger/Redoc
├── tasks/
│   ├── models.py          # Project va Task modellari
│   ├── serializers.py     # JSON <-> model, validatsiya
│   ├── views.py           # ViewSet'lar, qo'shimcha amallar
│   ├── urls.py            # Router va auth manzillari
│   ├── permissions.py     # Ruxsatlar
│   ├── pagination.py      # Sahifalash
│   ├── admin.py           # Admin panel
│   ├── tests.py           # 12 ta API testi
│   ├── migrations/
│   └── management/commands/seed.py   # demo ma'lumotlar
├── templates/index.html   # sahifa skeleti
└── static/
    ├── css/style.css      # dizayn
    └── js/app.js          # frontend mantiqi (fetch, render)
```

## Kompyuterda ishga tushirish

Python 3.12 yoki undan yangi versiya kerak.

```bash
# 1. Virtual muhit
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate      # macOS / Linux

# 2. Kutubxonalar
pip install -r requirements.txt

# 3. Ma'lumotlar bazasi va demo ma'lumotlar
python manage.py migrate
python manage.py seed

# 4. Serverni ishga tushirish
python manage.py runserver
```

Brauzerda: http://127.0.0.1:8000/ — sayt, http://127.0.0.1:8000/api/docs/ — Swagger.

Admin panel uchun: `python manage.py createsuperuser`, so'ng http://127.0.0.1:8000/admin/

Testlarni ishga tushirish:

```bash
python manage.py test
```

### Demo foydalanuvchilar (`seed` buyrug'i yaratadi)

| Login | Parol | Roli |
|---|---|---|
| `demo` | `demo12345` | oddiy foydalanuvchi |
| `ali` | `ali12345` | oddiy foydalanuvchi |

## API manzillari

| Metod | Manzil | Vazifasi | Kim uchun |
|---|---|---|---|
| GET | `/api/projects/` | Loyihalar ro'yxati | hamma |
| GET | `/api/tasks/` | Vazifalar ro'yxati (qidiruv, filtr, sahifalash) | hamma |
| POST | `/api/tasks/` | Yangi vazifa qo'shish | kirgan foydalanuvchi |
| GET | `/api/tasks/<id>/` | Bitta yozuv | hamma |
| PUT / PATCH | `/api/tasks/<id>/` | Tahrirlash | faqat egasi |
| DELETE | `/api/tasks/<id>/` | O'chirish | faqat egasi |
| POST | `/api/tasks/<id>/complete/` | Bajarildi ✓ | faqat egasi |
| POST | `/api/auth/login/` | Kirish (session cookie) | hamma |
| POST | `/api/auth/logout/` | Chiqish | kirgan foydalanuvchi |
| GET | `/api/auth/me/` | Joriy foydalanuvchi | kirgan foydalanuvchi |

Qidiruv va filtr namunasi: `curl "http://127.0.0.1:8000/api/tasks/?search=..."`

### Autentifikatsiya namunasi

Session autentifikatsiyada login'dan keyin brauzer `sessionid` cookie'ni o'zi yuboradi.
O'zgartiruvchi so'rovlarda (POST, PATCH, DELETE) `X-CSRFToken` sarlavhasi ham kerak —
`static/js/app.js` faylidagi `csrfToken()` funksiyasiga qarang. Eng oson sinash usuli —
sahifada "Kirish" tugmasi orqali kirib, so'ng `/api/docs/` (Swagger) da so'rov yuborish.

## GitHub'ga joylash

1. https://github.com → **New repository** → nomini kiriting (masalan `vazifalar-drf`) → **Create repository**.
2. Loyiha papkasida terminal oching va quyidagilarni bajaring (`<login>` o'rniga GitHub loginingiz):

```bash
git init
git add .
git commit -m "Vazifalar doskasi - DRF loyihasi"
git branch -M main
git remote add origin https://github.com/<login>/vazifalar-drf.git
git push -u origin main
```

Git o'rnatilmagan bo'lsa: repo sahifasida **uploading an existing file** havolasini bosib, zip ichidagi
**fayl va papkalarni** (zip faylning o'zini emas) sudrab tashlang va **Commit changes** bosing.

## Internetga chiqarish (Render.com, bepul)

1. https://render.com saytida **GitHub orqali** ro'yxatdan o'ting.
2. **New +** → **Blueprint** → GitHub repo'ingizni tanlang. Render `render.yaml` faylini o'zi o'qiydi.
3. `DJANGO_SUPERUSER_PASSWORD` so'ralganda admin panel uchun parol kiriting → **Apply**.
4. 3–5 daqiqada sayt tayyor bo'ladi: `https://vazifalar-xxxx.onrender.com` (aniq manzil Render panelida ko'rinadi).
   Admin panelga `admin` login va siz kiritgan parol bilan kirasiz.

Blueprint o'rniga qo'lda sozlash: **New +** → **Web Service** → repo, so'ng:

| Sozlama | Qiymat |
|---|---|
| Runtime | Python 3 |
| Build Command | `bash build.sh` |
| Start Command | `gunicorn core.wsgi:application` |
| Instance Type | Free |
| Environment | `PYTHON_VERSION` = `3.13.5`, `SECRET_KEY` = uzun tasodifiy matn, `DEBUG` = `False`, `DJANGO_SUPERUSER_PASSWORD` = admin paroli |

**Eslatmalar.** Bepul tarifda 15 daqiqa so'rov bo'lmasa servis "uxlab qoladi" — keyingi ochilish
taxminan 1 daqiqa davom etadi. SQLite bazasi bepul tarifda har qayta ishga tushishda boshlang'ich
(demo) holatga qaytadi. O'quv loyihasi uchun bu normal; doimiy saqlash uchun PostgreSQL ulanadi.

## Himoya uchun savollar

Loyihani topshirishda quyidagi savollarga o'z so'zlaringiz bilan javob bera olishingiz kerak:

1. Loyihada qaysi modellar bor va ular o'zaro qanday bog'langan? (`Project` → `Task`: ForeignKey, `on_delete`)
2. `TaskSerializer` nima ish qiladi? `read_only_fields` va ``validate_due_date`` nima uchun kerak?
3. `TaskViewSet` qaysi URL'larni hosil qiladi va bunda `DefaultRouter` qanday yordam beradi?
4. `perform_create` metodida `owner` qanday belgilanadi va nega u serializer'da faqat o'qiladi?
5. Session autentifikatsiya qanday ishlaydi? Login'dan keyin so'rovlarga nima qo'shiladi?
6. `IsOwnerOrReadOnly` ruxsati qanday tekshiriladi? Begona foydalanuvchi o'chirmoqchi bo'lsa nima bo'ladi?
7. `PageNumberPagination` qanday ishlaydi va throttling (`429 Too Many Requests`) nima uchun kerak?
8. Frontend (CSR) ma'lumotlarni qanday oladi? Bu SSR'dan nimasi bilan farq qiladi?
9. Hostingda `DEBUG=False` va `SECRET_KEY` nega muhit o'zgaruvchisida saqlanadi?
