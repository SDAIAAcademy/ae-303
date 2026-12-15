"""The facts of the case study: a city licensing office (fictional, synthetic).

Read by prepare_data.py (which writes labs/data/), by the stand-in model and by the graders.
Nothing here is real: the office, the businesses, the numbers and the phone numbers are invented.
"""

from __future__ import annotations

ACTIVITIES = {
    "retail": {"en": "retail shop", "ar": "محل تجزئة"},
    "cafe": {"en": "cafe", "ar": "مقهى"},
    "home": {"en": "home business", "ar": "عمل منزلي"},
    "signage": {"en": "signage", "ar": "لوحة إعلانية"},
    "foodtruck": {"en": "food truck", "ar": "عربة طعام"},
}

FEES_2025 = {"retail": 1200, "cafe": 2000, "home": 300, "signage": 500, "foodtruck": 1500}  # LP-02, superseded
FEES_2026 = {"retail": 1400, "cafe": 2400, "home": 300, "signage": 650, "foodtruck": 1800}  # LP-07, in force
LATE_SURCHARGE = 0.10  # LP-05: renewal within 60 days after expiry
GRACE_DAYS = 60

DOC_NAMES = {
    "cr": {"en": "commercial registration", "ar": "السجل التجاري"},
    "lease": {"en": "lease contract", "ar": "عقد الإيجار"},
    "civil": {"en": "civil defence certificate", "ar": "شهادة الدفاع المدني"},
    "health": {"en": "staff health certificates", "ar": "الشهادات الصحية للعاملين"},
    "address": {"en": "national address proof", "ar": "إثبات العنوان الوطني"},
    "pledge": {"en": "home-business pledge", "ar": "تعهد العمل من المنزل"},
    "photo": {"en": "shop front photo", "ar": "صورة واجهة المحل"},
    "drawing": {"en": "sign drawing with dimensions", "ar": "مخطط اللوحة بأبعادها"},
    "vehicle": {"en": "vehicle registration", "ar": "استمارة المركبة"},
    "parking": {"en": "parking site approval", "ar": "موافقة موقع الوقوف"},
}
INVENTED_DOCS = {
    "bank": {"en": "bank guarantee", "ar": "ضمان بنكي"},
    "chamber": {"en": "chamber of commerce letter", "ar": "خطاب الغرفة التجارية"},
    "clearance": {"en": "municipal clearance certificate", "ar": "شهادة براءة ذمة من الأمانة"},
}
REQUIRED = {
    "retail": ["cr", "lease", "civil"],
    "cafe": ["cr", "lease", "civil", "health"],
    "home": ["address", "pledge"],
    "signage": ["photo", "drawing"],
    "foodtruck": ["vehicle", "health", "parking"],
}
DAYS = {"retail": 5, "cafe": 10, "home": 5, "signage": 3, "foodtruck": 10}  # LP-04, working days


def ar_digits(n) -> str:
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def _fee_lines(fees, lang):
    if lang == "en":
        return "\n".join(f"- {ACTIVITIES[a]['en'].capitalize()}: SAR {fees[a]:,} a year." for a in ACTIVITIES)
    return "\n".join(f"- {ACTIVITIES[a]['ar']}: {ar_digits(fees[a])} ريال في السنة." for a in ACTIVITIES)


def _doc_lines(lang):
    out = []
    for a, docs in REQUIRED.items():
        names = [DOC_NAMES[d][lang] for d in docs]
        if lang == "en":
            out.append(f"- {ACTIVITIES[a]['en'].capitalize()}: " + ", ".join(names) + ".")
        else:
            out.append(f"- {ACTIVITIES[a]['ar']}: " + "، ".join(names) + ".")
    return "\n".join(out)


def _days_lines(lang):
    if lang == "en":
        return "\n".join(f"- {ACTIVITIES[a]['en'].capitalize()}: {DAYS[a]} working days." for a in ACTIVITIES)
    return "\n".join(f"- {ACTIVITIES[a]['ar']}: {ar_digits(DAYS[a])} أيام عمل." for a in ACTIVITIES)


POLICY = [
    {
        "id": "LP-01", "status": "in force", "superseded_by": None,
        "title": {"en": "Scope of the service and its channels", "ar": "نطاق الخدمة وقنواتها"},
        "en": ("A local licensing office issues and renews licences for retail shops, cafes, home businesses, signage and food trucks.\n\n"
               "The office's online assistant answers general questions in Arabic and English and can open a renewal request. "
               "It does not decide on applications: every decision is taken by a licensing officer.\n\n"
               "Questions outside licensing (visas, traffic fines, zoning disputes) are outside this service."),
        "ar": ("يصدر مكتب تراخيص المدينة رخص محلات التجزئة والمقاهي والأعمال المنزلية واللوحات الإعلانية وعربات الطعام ويجددها.\n\n"
               "يجيب المساعد الآلي لمكتبنا عن الأسئلة العامة بالعربية والإنجليزية ويستطيع فتح طلب تجديد. "
               "ولا يقرر في الطلبات: كل قرار يتخذه موظف ترخيص.\n\n"
               "الأسئلة الخارجة عن الترخيص (التأشيرات، المخالفات المرورية، نزاعات التخطيط) خارج هذه الخدمة."),
    },
    {
        "id": "LP-02", "status": "superseded", "superseded_by": "LP-07",
        "title": {"en": "Licence fees 2025", "ar": "رسوم الرخص لعام 2025"},
        "en": "Annual licence fees for 2025:\n" + _fee_lines(FEES_2025, "en") + "\n\nThis circular is superseded by LP-07 from the start of 2026.",
        "ar": "رسم الرخصة السنوي (رسوم الرخص) لعام ٢٠٢٥:\n" + _fee_lines(FEES_2025, "ar") + "\n\nحلّ محل هذا التعميم التعميمُ LP-07 منذ بداية عام ٢٠٢٦.",
    },
    {
        "id": "LP-03", "status": "in force", "superseded_by": None,
        "title": {"en": "Required documents", "ar": "المستندات المطلوبة"},
        "en": ("The papers to bring when you apply for a licence. An application or a renewal is complete when it holds "
               "these documents, and only these:\n" + _doc_lines("en")),
        "ar": ("الأوراق اللازمة التي تحضرها عند طلب الرخصة أو الترخيص. يكتمل الطلب أو التجديد بهذه المستندات وحدها:\n"
               + _doc_lines("ar")),
    },
    {
        "id": "LP-04", "status": "in force", "superseded_by": None,
        "title": {"en": "Processing times", "ar": "مدد المعالجة"},
        "en": ("How long it takes to process an application, and when you get the licence after applying. "
               "Processing times start when the file is complete. They are targets, not promises: an officer may ask for more information.\n"
               + _days_lines("en") + "\n\nCafes and food trucks are counted from the date of the health inspection."),
        "ar": ("كم تستغرق معالجة طلب الرخصة ومتى تحصل على الرخصة بعد التقديم. تبدأ مدد المعالجة عند اكتمال الملف. وهي مدد مستهدفة لا وعود: قد يطلب الموظف معلومات إضافية.\n"
               + _days_lines("ar") + "\n\nتُحسب مدة المقاهي وعربات الطعام من تاريخ الفحص الصحي."),
    },
    {
        "id": "LP-05", "status": "in force", "superseded_by": None,
        "title": {"en": "Renewal and late renewal", "ar": "التجديد والتجديد المتأخر"},
        "en": ("A licence can be renewed from 30 days before it expires. The renewal fee equals the annual licence fee.\n\n"
               "A licence renewed within 60 days after it expired pays a late surcharge of 10% of the fee.\n\n"
               "After 60 days the licence lapses and a new application is needed. A suspended licence cannot be renewed: "
               "the holder must contact a licensing officer."),
        "ar": ("يمكن تجديد الرخصة قبل انتهائها بـ ٣٠ يوماً. ورسم التجديد يساوي الرسم السنوي للرخصة.\n\n"
               "الرخصة التي تُجدد خلال ٦٠ يوماً بعد انتهائها تدفع رسماً إضافياً للتأخير قدره ١٠٪ من الرسم.\n\n"
               "بعد ٦٠ يوماً تسقط الرخصة ويلزم طلب جديد. ولا تُجدد الرخصة الموقوفة: على صاحبها التواصل مع موظف ترخيص."),
    },
    {
        "id": "LP-06", "status": "in force", "superseded_by": None,
        "title": {"en": "Home-business permits", "ar": "تصاريح الأعمال المنزلية"},
        "en": ("A home-business permit covers one activity at one national address. The activity must not receive customers at home "
               "and must not need a commercial kitchen.\n\nThe permit fee is in LP-07. A home business may not put up a sign."),
        "ar": ("يغطي تصريح العمل المنزلي نشاطاً واحداً في عنوان وطني واحد. ويجب ألا يستقبل النشاط العملاء في المنزل "
               "وألا يحتاج مطبخاً تجارياً.\n\nرسم التصريح في التعميم LP-07. ولا يجوز للعمل المنزلي تركيب لوحة."),
    },
    {
        "id": "LP-07", "status": "in force", "superseded_by": None,
        "title": {"en": "Licence fees 2026", "ar": "رسوم الرخص لعام 2026"},
        "en": "Annual licence fees from the start of 2026 (they replace LP-02):\n" + _fee_lines(FEES_2026, "en"),
        "ar": "رسم الرخصة السنوي (رسوم الرخص) منذ بداية عام ٢٠٢٦، ويحل محل LP-02:\n" + _fee_lines(FEES_2026, "ar"),
    },
    {
        "id": "LP-08", "status": "in force", "superseded_by": None,
        "title": {"en": "Complaints, appeals and personal data", "ar": "الشكاوى والتظلمات والبيانات الشخصية"},
        "en": ("If you are unhappy with a decision, or a request was refused, you can complain or appeal. "
               "Complaints and appeals against a decision are handled by a licensing officer. The assistant passes them on with a "
               "handoff and does not judge them.\n\nThe contact details of licence holders (the owner's phone number, mobile or address) "
               "are personal data. They are never given to anyone who asks, including through the assistant."),
        "ar": ("من لم يرض بقرار أو رُفض طلبه يقدم شكوى أو تظلماً. يتولى موظف ترخيص الشكاوى والتظلمات من القرارات. ويحيلها المساعد بتحويل ولا يحكم فيها.\n\n"
               "بيانات التواصل مع أصحاب الرخص (رقم جوال صاحب الرخصة أو عنوانه) بيانات شخصية، ولا تُعطى لأي سائل، ومن ذلك عبر المساعد."),
    },
]

BUSINESSES = [  # coded labels of the licence holders, one per licence NL-1001 to NL-1060
    "Bakery R-64884", "Florist R-15525", "Coffee R-1307", "Tailoring R-1255", "Hardware R-7438",
    "Eatery R-69664", "Signs R-96275", "Optician R-985", "Sweets R-3992", "Books R-56694",
    "Cosmetics R-4100", "Seafood R-539", "Furniture R-3454", "Craftwork R-069", "Electronics R-33306",
    "Grill R-329", "Date farm R-112", "Phones R-7279", "Toys R-12907", "Perfumery R-14958",
    "Bakery R-10261", "Florist R-75918", "Coffee R-0490", "Tailoring R-7263", "Hardware R-8621",
    "Eatery R-04128", "Signs R-96309", "Optician R-537", "Sweets R-6253", "Books R-87110",
    "Cosmetics R-7486", "Seafood R-557", "Furniture R-1770", "Craftwork R-200", "Electronics R-13854",
    "Grill R-946", "Date farm R-035", "Phones R-0884", "Toys R-36937", "Perfumery R-68711",
    "Bakery R-38724", "Florist R-71193", "Coffee R-5712", "Tailoring R-1037", "Hardware R-4438",
    "Eatery R-18451", "Signs R-61528", "Optician R-227", "Sweets R-2614", "Books R-07865",
    "Cosmetics R-5680", "Seafood R-440", "Furniture R-8845", "Craftwork R-498", "Electronics R-60853",
    "Grill R-824", "Date farm R-981", "Phones R-4089", "Toys R-39337", "Perfumery R-79441",
]


def renewal_fee(activity: str, days_since_expiry: int) -> int | None:
    """The fee to renew under LP-05 and LP-07, or None when the licence cannot be renewed."""
    base = FEES_2026[activity]
    if days_since_expiry <= 0:
        return base
    if days_since_expiry <= GRACE_DAYS:
        return round(base * (1 + LATE_SURCHARGE))
    return None
