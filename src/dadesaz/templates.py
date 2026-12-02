"""10 complete Persian relational domain templates for DADEHSAZ."""

from __future__ import annotations

from dadesaz.schema import DatasetSchema

TEMPLATES: dict[str, dict] = {
    "ecommerce": {
        "name": "ecommerce",
        "title_fa": "تجارت الکترونیک (فروشگاه و سفارش‌ها)",
        "title_en": "E-Commerce (Customers, Products, Orders)",
        "schema": {
            "name": "ecommerce",
            "seed": 42,
            "tables": [
                {
                    "name": "customers",
                    "count": 50,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "full_name", "type": "full_name"},
                        {"name": "phone", "type": "phone", "unique": True},
                        {"name": "national_id", "type": "national_id"},
                        {"name": "city", "type": "city"},
                        {"name": "address", "type": "address"},
                        {"name": "joined_jalali", "type": "jalali_date"},
                    ],
                },
                {
                    "name": "products",
                    "count": 30,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "title", "type": "product_name"},
                        {"name": "category", "type": "enum", "choices": ["الکترونیک", "لوازم اداری", "کتاب", "پوشاک"]},
                        {"name": "price_toman", "type": "price_toman", "min_value": 120000, "max_value": 15000000},
                        {"name": "in_stock", "type": "bool"},
                    ],
                },
                {
                    "name": "orders",
                    "count": 100,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "customer_id", "type": "fk", "references": {"table": "customers", "field": "id"}},
                        {"name": "product_ids", "type": "fk", "references": {"table": "products", "field": "id", "cardinality": "many_to_many"}},
                        {"name": "status", "type": "enum", "choices": ["پرداخت‌شده", "در حال ارسال", "تحویل‌شده", "لغو شده"], "weights": [0.4, 0.25, 0.25, 0.1]},
                        {"name": "total_toman", "type": "price_toman"},
                        {"name": "payment_card_test", "type": "card_placeholder"},
                        {"name": "order_date_jalali", "type": "jalali_date"},
                    ],
                },
            ],
        },
    },
    "inventory": {
        "name": "inventory",
        "title_fa": "انبارداری و زنجیره تأمین",
        "title_en": "Inventory & Warehousing",
        "schema": {
            "name": "inventory",
            "seed": 42,
            "tables": [
                {
                    "name": "warehouses",
                    "count": 10,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "province", "type": "province"},
                        {"name": "city", "type": "city"},
                        {"name": "manager", "type": "full_name"},
                    ],
                },
                {
                    "name": "stock_items",
                    "count": 80,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "warehouse_id", "type": "fk", "references": {"table": "warehouses", "field": "id"}},
                        {"name": "sku_name", "type": "product_name"},
                        {"name": "quantity", "type": "int", "min_value": 0, "max_value": 500},
                        {"name": "unit_price_toman", "type": "price_toman"},
                        {"name": "updated_jalali", "type": "jalali_date"},
                    ],
                },
            ],
        },
    },
    "crm": {
        "name": "crm",
        "title_fa": "مدیریت ارتباط با مشتری (CRM)",
        "title_en": "CRM (Accounts, Leads, Interactions)",
        "schema": {
            "name": "crm",
            "seed": 42,
            "tables": [
                {
                    "name": "accounts",
                    "count": 30,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "company_name", "type": "company"},
                        {"name": "city", "type": "city"},
                        {"name": "industry", "type": "enum", "choices": ["نرم‌افزار", "مالی", "خرده‌فروشی", "آموزش"]},
                    ],
                },
                {
                    "name": "contacts",
                    "count": 70,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "account_id", "type": "fk", "references": {"table": "accounts", "field": "id"}},
                        {"name": "full_name", "type": "full_name"},
                        {"name": "phone", "type": "phone"},
                        {"name": "email", "type": "email"},
                        {"name": "stage", "type": "enum", "choices": ["سرنخ جدید", "مذاکره", "قرارداد", "از دست رفته"]},
                    ],
                },
            ],
        },
    },
    "online_shop": {
        "name": "online_shop",
        "title_fa": "فروشگاه اینترنتی و سبد خرید",
        "title_en": "Online Shop & Carts",
        "schema": {
            "name": "online_shop",
            "seed": 42,
            "tables": [
                {
                    "name": "shoppers",
                    "count": 40,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "full_name", "type": "full_name"},
                        {"name": "postal_code", "type": "postal_code"},
                        {"name": "address", "type": "address"},
                    ],
                },
                {
                    "name": "invoices",
                    "count": 80,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "shopper_id", "type": "fk", "references": {"table": "shoppers", "field": "id"}},
                        {"name": "payable_label", "type": "price_toman_formatted"},
                        {"name": "rial_label", "type": "price_rial_formatted"},
                        {"name": "issued_jalali", "type": "jalali_date", "persian_digits": True},
                    ],
                },
            ],
        },
    },
    "customer_support": {
        "name": "customer_support",
        "title_fa": "پشتیبانی مشتریان و تیکت‌ها",
        "title_en": "Customer Support & Tickets",
        "schema": {
            "name": "customer_support",
            "seed": 42,
            "tables": [
                {
                    "name": "agents",
                    "count": 15,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "full_name", "type": "full_name"},
                        {"name": "department", "type": "enum", "choices": ["فنی", "مالی", "فروش"]},
                    ],
                },
                {
                    "name": "tickets",
                    "count": 90,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "agent_id", "type": "fk", "references": {"table": "agents", "field": "id"}},
                        {"name": "priority", "type": "enum", "choices": ["عادی", "مهم", "فوری"]},
                        {"name": "message", "type": "text"},
                        {"name": "created_jalali", "type": "jalali_date"},
                    ],
                },
            ],
        },
    },
    "subscriptions": {
        "name": "subscriptions",
        "title_fa": "سامانه اشتراک و تمدید دوره‌ای",
        "title_en": "Subscriptions & Billing",
        "schema": {
            "name": "subscriptions",
            "seed": 42,
            "tables": [
                {
                    "name": "plans",
                    "count": 5,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "tier", "type": "enum", "choices": ["رایگان", "حرفه‌ای", "تیمی", "سازمانی"]},
                        {"name": "monthly_toman", "type": "price_toman", "min_value": 100000, "max_value": 5000000},
                    ],
                },
                {
                    "name": "subscribers",
                    "count": 60,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "plan_id", "type": "fk", "references": {"table": "plans", "field": "id"}},
                        {"name": "full_name", "type": "full_name"},
                        {"name": "auto_renew", "type": "bool"},
                        {"name": "renewal_jalali", "type": "jalali_date"},
                    ],
                },
            ],
        },
    },
    "saas": {
        "name": "saas",
        "title_fa": "پلتفرم نرم‌افزار ابری (SaaS)",
        "title_en": "SaaS Workspaces & Users",
        "schema": {
            "name": "saas",
            "seed": 42,
            "tables": [
                {
                    "name": "workspaces",
                    "count": 20,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "org_name", "type": "company"},
                        {"name": "region", "type": "enum", "choices": ["ir-thr-1", "ir-mhd-1", "eu-central"]},
                    ],
                },
                {
                    "name": "members",
                    "count": 80,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "workspace_id", "type": "fk", "references": {"table": "workspaces", "field": "id"}},
                        {"name": "full_name", "type": "full_name"},
                        {"name": "email", "type": "email", "unique": True},
                        {"name": "role", "type": "enum", "choices": ["مدیر", "توسعه‌دهنده", "بازبین"]},
                    ],
                },
            ],
        },
    },
    "booking": {
        "name": "booking",
        "title_fa": "سامانه رزرواسیون و نوبت‌دهی",
        "title_en": "Booking & Appointments",
        "schema": {
            "name": "booking",
            "seed": 42,
            "tables": [
                {
                    "name": "venues",
                    "count": 12,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "city", "type": "city"},
                        {"name": "address", "type": "address"},
                    ],
                },
                {
                    "name": "reservations",
                    "count": 75,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "venue_id", "type": "fk", "references": {"table": "venues", "field": "id"}},
                        {"name": "guest_name", "type": "full_name"},
                        {"name": "guest_phone", "type": "phone"},
                        {"name": "checkin_jalali", "type": "jalali_date"},
                        {"name": "checkin_gregorian", "type": "gregorian_date"},
                    ],
                },
            ],
        },
    },
    "education": {
        "name": "education",
        "title_fa": "پلتفرم آموزش آنلاین و دوره‌ها",
        "title_en": "Education & Online Courses",
        "schema": {
            "name": "education",
            "seed": 42,
            "tables": [
                {
                    "name": "courses",
                    "count": 15,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "instructor", "type": "full_name"},
                        {"name": "topic", "type": "enum", "choices": ["مهندسی نرم‌افزار", "هوش مصنوعی", "دواپس", "طراحی رابط"]},
                        {"name": "tuition_toman", "type": "price_toman"},
                    ],
                },
                {
                    "name": "enrollments",
                    "count": 90,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "course_id", "type": "fk", "references": {"table": "courses", "field": "id"}},
                        {"name": "student_name", "type": "full_name"},
                        {"name": "score", "type": "float", "min_value": 0, "max_value": 20, "distribution": "normal", "mean": 16, "stddev": 2.5},
                        {"name": "enrolled_jalali", "type": "jalali_date"},
                    ],
                },
            ],
        },
    },
    "employees": {
        "name": "employees",
        "title_fa": "منابع انسانی و مدیریت کارکنان",
        "title_en": "Employee Management & HR",
        "schema": {
            "name": "employees",
            "seed": 42,
            "tables": [
                {
                    "name": "departments",
                    "count": 8,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "name", "type": "enum", "choices": ["مهندسی", "محصول", "زیرساخت", "پشتیبانی", "مالی"]},
                        {"name": "province", "type": "province"},
                    ],
                },
                {
                    "name": "staff",
                    "count": 60,
                    "fields": [
                        {"name": "id", "type": "int", "unique": True},
                        {"name": "department_id", "type": "fk", "references": {"table": "departments", "field": "id"}},
                        {"name": "full_name", "type": "full_name"},
                        {"name": "national_id_test", "type": "national_id"},
                        {"name": "phone", "type": "phone"},
                        {"name": "hired_jalali", "type": "jalali_date"},
                        {"name": "salary_toman", "type": "price_toman", "min_value": 15000000, "max_value": 95000000},
                    ],
                },
            ],
        },
    },
}


def list_templates() -> list[dict]:
    return [
        {
            "name": k,
            "title_fa": v["title_fa"],
            "title_en": v["title_en"],
            "tables": [t["name"] for t in v["schema"]["tables"]],
        }
        for k, v in TEMPLATES.items()
    ]


def get_template_schema(name: str) -> DatasetSchema:
    if name not in TEMPLATES:
        raise KeyError(f"Unknown template '{name}'. Available: {', '.join(TEMPLATES.keys())}")
    return DatasetSchema.model_validate(TEMPLATES[name]["schema"])
