"""
database.py — SQLite backend for Edge-Agri Pro
Tables: users, admins, chat_logs, detections, knowledge_base, market_prices, activity_log
"""
import sqlite3, bcrypt, os, datetime, json
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "agri_pro.db")

@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS farmer_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_name TEXT NOT NULL,
            district TEXT,
            lang TEXT DEFAULT 'bn',
            ip_address TEXT,
            login_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            farmer_name TEXT,
            district TEXT,
            lang TEXT,
            role TEXT,
            message TEXT,
            image_used INTEGER DEFAULT 0,
            voice_used INTEGER DEFAULT 0,
            model_used TEXT DEFAULT 'gemini',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_name TEXT,
            district TEXT,
            image_name TEXT,
            plant_type TEXT,
            detected_class TEXT,
            confidence REAL,
            severity TEXT,
            is_healthy INTEGER,
            model_used TEXT DEFAULT 'yolov8',
            recommendation TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS knowledge_base (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            question_bn TEXT NOT NULL,
            answer_bn TEXT NOT NULL,
            question_en TEXT,
            answer_en TEXT,
            question_zh TEXT,
            answer_zh TEXT,
            source TEXT DEFAULT 'BRRI Manual 2024',
            keywords TEXT,
            usage_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS market_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_name_bn TEXT NOT NULL,
            crop_name_en TEXT NOT NULL,
            crop_name_zh TEXT,
            unit_bn TEXT,
            unit_en TEXT,
            price_bdt REAL,
            price_change REAL DEFAULT 0,
            district TEXT DEFAULT 'all',
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            actor TEXT,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        # Seed admin if not exists
        cur = conn.execute("SELECT COUNT(*) FROM admins")
        if cur.fetchone()[0] == 0:
            pw = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode()
            conn.execute("INSERT INTO admins (username, password_hash, email) VALUES (?,?,?)",
                         ("admin", pw, "admin@edgeagri.bd"))
        # Seed knowledge base
        _seed_kb(conn)
        # Seed market prices
        _seed_market(conn)

def _seed_kb(conn):
    cur = conn.execute("SELECT COUNT(*) FROM knowledge_base")
    if cur.fetchone()[0] > 0:
        return
    entries = [
        ("ধানের রোগ","ধানে ব্লাস্ট রোগ হলে কী করবো?",
         "ব্লাস্ট রোগ Magnaporthe oryzae ছত্রাক দ্বারা হয়। লক্ষণ: পাতায় হীরার আকৃতির ধূসর দাগ। প্রতিকার: ট্রাইসাইক্লাজোল ০.১% স্প্রে করুন। শীষ বের হওয়ার ৫-৭ দিন আগে স্প্রে করুন। রোগ প্রতিরোধী জাত BRRI dhan28 ব্যবহার করুন।",
         "What to do if rice has blast disease?",
         "Rice blast is caused by Magnaporthe oryzae fungus. Symptoms: diamond-shaped gray spots on leaves. Treatment: spray Tricyclazole 0.1%. Spray 5-7 days before heading. Use resistant variety BRRI dhan28.",
         "水稻稻瘟病怎么处理？",
         "水稻稻瘟病由稻瘟病菌引起。症状：叶片上出现菱形灰色斑点。处理方法：喷施三环唑0.1%。在穗期前5-7天喷施。使用抗病品种BRRI dhan28。",
         "BRRI Plant Pathology Manual","blast,rice,fungus,ব্লাস্ট,ধান"),

        ("ধানের রোগ","ধানে বাদামি দাগ রোগ হলে কী করবো?",
         "বাদামি দাগ রোগ Helminthosporium oryzae ছত্রাক দ্বারা হয়। বীজ শোধন করুন ভিটাভ্যাক্স ২ গ্রাম/কেজি বীজে। মানসম্পন্ন বীজ ব্যবহার করুন। পটাশ সার সঠিকভাবে প্রয়োগ করুন।",
         "What to do for brown spot disease in rice?",
         "Brown spot is caused by Helminthosporium oryzae. Treat seeds with Vitavax 2g/kg. Use quality seeds. Apply potash fertilizer properly.",
         "水稻褐斑病怎么处理？",
         "褐斑病由水稻长蠕孢引起。用2克/公斤种子的Vitavax处理种子。使用优质种子。正确施用钾肥。",
         "BRRI Manual","brown spot,বাদামি দাগ,ছত্রাক"),

        ("সার ব্যবস্থাপনা","বোরো ধানে কত সার দিতে হয়?",
         "বোরো ধানে প্রতি বিঘায়: ইউরিয়া ২৭ কেজি, TSP ১৪ কেজি, MOP ১১ কেজি, জিপসাম ৮ কেজি। ইউরিয়া তিন ভাগে দিন: শেষ জমি তৈরিতে ১/৩, কুশি পর্যায়ে ১/৩, থোড় পর্যায়ে ১/৩।",
         "How much fertilizer for Boro rice?",
         "Per bigha for Boro rice: Urea 27kg, TSP 14kg, MOP 11kg, Gypsum 8kg. Apply urea in 3 splits: 1/3 at final land prep, 1/3 at tillering, 1/3 at panicle initiation.",
         "博罗水稻施肥量是多少？",
         "博罗水稻每比加：尿素27公斤，TSP 14公斤，MOP 11公斤，石膏8公斤。分3次施用尿素：最后整地时1/3，分蘖期1/3，穗分化期1/3。",
         "BRRI Fertilizer Guide","urea,fertilizer,boro,সার,বোরো"),

        ("সেচ ব্যবস্থাপনা","AWD সেচ পদ্ধতি কী?",
         "AWD (Alternate Wetting and Drying) বা পর্যায়ক্রমিক ভেজানো ও শুকানো পদ্ধতি। একটি পাইপ মাটিতে ৩০ সেমি পুঁতুন। পাইপে পানি দেখলে সেচ দেবেন না। পানির স্তর ১৫ সেমি নিচে গেলে সেচ দিন। এই পদ্ধতিতে ৩০% পানি সাশ্রয় হয়।",
         "What is AWD irrigation method?",
         "AWD (Alternate Wetting and Drying) method: bury a pipe 30cm in soil. Don't irrigate when water is visible in pipe. Irrigate when water level goes 15cm below ground. Saves 30% water.",
         "什么是AWD灌溉方法？",
         "AWD（交替湿润与干燥）方法：将管子埋入土中30厘米。当管中有水时不要灌溉。当水位低于地面15厘米时灌溉。节水30%。",
         "BRRI Water Management","AWD,irrigation,water,সেচ,পানি"),

        ("পোকামাকড়","মাজরা পোকা দমন কীভাবে করবো?",
         "মাজরা পোকা (Stem borer) ধানের প্রধান শত্রু। লক্ষণ: মরা ডিপ বা মরা শীষ। প্রতিকার: ফেরোমন ট্র্যাপ স্থাপন করুন (প্রতি ২০ শতকে ১টি)। কার্বোফুরান ৫জি দানাদার সার দিন। আলোর ফাঁদ ব্যবহার করুন।",
         "How to control stem borer in rice?",
         "Stem borer is main rice pest. Symptoms: dead heart or white ear. Control: install pheromone traps (1 per 20 decimals). Apply Carbofuran 5G granules. Use light traps.",
         "如何防治水稻螟虫？",
         "螟虫是水稻主要害虫。症状：枯心苗或白穗。防治：安装信息素诱捕器（每20厘地1个）。施用Carbofuran 5G颗粒。使用灯光诱捕。",
         "BRRI Pest Management","stem borer,মাজরা,পোকা,pest"),

        ("আবহাওয়া ও মৌসুম","বন্যায় ধান ডুবে গেলে কী করবো?",
         "বন্যা থেকে বাঁচতে: ভাসমান ধান চাষ করুন। পানি নামার পর সাথে সাথে ইউরিয়া স্প্রে করুন। BRRI dhan52 বন্যা সহনশীল জাত ব্যবহার করুন। Sub1 জিন সম্পন্ন জাত ১৭ দিন পানির নিচে টিকে থাকে।",
         "What to do when rice is submerged in flood?",
         "For flood: use floating rice cultivation. Apply urea spray immediately after water recedes. Use flood-tolerant BRRI dhan52. Sub1 gene varieties can survive 17 days underwater.",
         "洪水淹没水稻时怎么办？",
         "应对洪水：种植浮水稻。水退后立即喷施尿素。使用耐涝品种BRRI dhan52。含Sub1基因的品种可在水下存活17天。",
         "BRRI Disaster Management","flood,বন্যা,water logging"),

        ("মাটি পরীক্ষা","মাটি পরীক্ষা কেন করবো?",
         "মাটি পরীক্ষার মাধ্যমে জানা যায়: মাটির pH, জৈব পদার্থ, নাইট্রোজেন, ফসফরাস, পটাশিয়ামের পরিমাণ। সঠিক সার দিতে পারবেন। অতিরিক্ত সার খরচ কমবে। উপজেলা কৃষি অফিসে বিনামূল্যে মাটি পরীক্ষা করা যায়।",
         "Why test soil?",
         "Soil testing reveals: pH, organic matter, N, P, K levels. You can apply correct fertilizer. Reduces excess fertilizer cost. Free soil testing at Upazila Agriculture Office.",
         "为什么要检测土壤？",
         "土壤检测可了解：pH值、有机质、氮磷钾含量。可以正确施肥。减少过量施肥成本。县农业局可免费检测土壤。",
         "BRRI Soil Science","soil,মাটি,pH,fertilizer"),

        ("বীজ ব্যবস্থাপনা","ভালো বীজ কীভাবে চিনবো?",
         "ভালো বীজের বৈশিষ্ট্য: লবণ পানি পরীক্ষায় ডুবে যায় (১০% NaCl দ্রবণ)। অঙ্কুরোদগম হার ৮০% এর বেশি। পরিষ্কার, রোগমুক্ত, সমআকৃতির। BADC বা BRAC এর সার্টিফাইড বীজ ব্যবহার করুন।",
         "How to identify good seeds?",
         "Good seed characteristics: sinks in salt water test (10% NaCl solution). Germination rate over 80%. Clean, disease-free, uniform size. Use certified seeds from BADC or BRAC.",
         "如何识别好种子？",
         "优质种子特征：在盐水测试中下沉（10% NaCl溶液）。发芽率超过80%。干净、无病、大小均匀。使用BADC或BRAC认证种子。",
         "BRRI Seed Technology","seed,বীজ,germination,অঙ্কুরোদগম"),

        ("জৈব চাষ","জৈব সার কীভাবে বানাবো?",
         "কম্পোস্ট সার তৈরি: গোবর, খড়, শাকসবজির অবশিষ্ট একসাথে স্তূপ করুন। ৩-৪ মাস রাখুন। মাঝে মাঝে উল্টিয়ে দিন। ভার্মিকম্পোস্ট: কেঁচো দিয়ে ৪৫ দিনে তৈরি। জৈব সার মাটির গুণাগুণ বাড়ায়।",
         "How to make organic fertilizer?",
         "Compost making: pile cow dung, straw, vegetable waste together. Keep 3-4 months. Turn occasionally. Vermicompost: made with earthworms in 45 days. Organic fertilizer improves soil quality.",
         "如何制作有机肥？",
         "堆肥制作：将牛粪、秸秆、蔬菜废料堆在一起。保存3-4个月。偶尔翻动。蚯蚓粪：用蚯蚓45天制成。有机肥改善土壤质量。",
         "Organic Farming Guide","organic,জৈব,compost,কম্পোস্ট"),

        ("ফসল কাটা","কখন ধান কাটতে হবে?",
         "ধান কাটার সঠিক সময়: ৮০-৮৫% শীষ পাকলে। দানা শক্ত হলে নখ দিয়ে দাবালে দাগ থাকবে না। শীষের রং সোনালি হলে। সকালে কাটুন, তাপমাত্রা কম থাকে। কাটার পর দ্রুত মাড়াই করুন।",
         "When to harvest rice?",
         "Right time to harvest: when 80-85% of panicles are ripe. Grain is hard - no mark when pressed with fingernail. Panicles turn golden color. Harvest in morning when temperature is low. Thresh quickly after cutting.",
         "什么时候收割水稻？",
         "收割时机：80-85%穗子成熟时。籽粒坚硬——用指甲按压不留痕迹。穗子变金黄色。早晨收割，温度低。收割后迅速脱粒。",
         "BRRI Harvest Guide","harvest,কাটা,পাকা,grain"),
    ]
    conn.executemany("""
        INSERT INTO knowledge_base
        (category,question_bn,answer_bn,question_en,answer_en,question_zh,answer_zh,source,keywords)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, entries)

def _seed_market(conn):
    cur = conn.execute("SELECT COUNT(*) FROM market_prices")
    if cur.fetchone()[0] > 0:
        return
    prices = [
        ("ধান (সাধারণ)","Rice (Common)","大米（普通）","প্রতি মণ","per maund","每马温",900,2.5),
        ("ধান (BRRI 28)","Rice (BRRI 28)","大米（BRRI 28）","প্রতি মণ","per maund","每马温",1080,1.2),
        ("আলু","Potato","土豆","প্রতি কেজি","per kg","每公斤",35,-0.8),
        ("মরিচ","Chili","辣椒","প্রতি কেজি","per kg","每公斤",180,5.3),
        ("পেঁয়াজ","Onion","洋葱","প্রতি কেজি","per kg","每公斤",65,1.8),
        ("ভুট্টা","Corn","玉米","প্রতি মণ","per maund","每马温",740,3.1),
        ("টমেটো","Tomato","西红柿","প্রতি কেজি","per kg","每公斤",45,-2.3),
        ("বাঁধাকপি","Cabbage","卷心菜","প্রতি কেজি","per kg","每公斤",28,0.0),
        ("বেগুন","Brinjal","茄子","প্রতি কেজি","per kg","每公斤",40,1.5),
        ("গরুর দুধ","Cow Milk","牛奶","প্রতি লিটার","per liter","每升",75,0.0),
    ]
    conn.executemany("""
        INSERT INTO market_prices
        (crop_name_bn,crop_name_en,crop_name_zh,unit_bn,unit_en,unit_zh,price_bdt,price_change)
        VALUES (?,?,?,?,?,?,?,?)
    """, prices)

# ── Auth ──────────────────────────────────────────────────────────
def verify_admin(username: str, password: str) -> bool:
    with get_conn() as conn:
        row = conn.execute("SELECT password_hash FROM admins WHERE username=?", (username,)).fetchone()
        if row and bcrypt.checkpw(password.encode(), row["password_hash"].encode()):
            conn.execute("UPDATE admins SET last_login=CURRENT_TIMESTAMP WHERE username=?", (username,))
            log_activity("admin_login", username, f"Login at {datetime.datetime.now()}")
            return True
    return False

def add_admin(username, password, email=""):
    pw = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    with get_conn() as conn:
        conn.execute("INSERT OR IGNORE INTO admins (username,password_hash,email) VALUES (?,?,?)",
                     (username, pw, email))

# ── Farmer sessions ──────────────────────────────────────────────
def log_farmer_session(name, district, lang):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO farmer_sessions (farmer_name,district,lang) VALUES (?,?,?)",
            (name, district, lang))
        return cur.lastrowid

def get_farmer_sessions(limit=200):
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM farmer_sessions ORDER BY login_at DESC LIMIT ?", (limit,)).fetchall()]

# ── Chat logs ─────────────────────────────────────────────────────
def log_chat(session_id, farmer_name, district, lang, role, message,
             image_used=0, voice_used=0, model="gemini"):
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO chat_logs
            (session_id,farmer_name,district,lang,role,message,image_used,voice_used,model_used)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (session_id, farmer_name, district, lang, role, message,
              image_used, voice_used, model))

def get_chat_logs(limit=500):
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM chat_logs ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()]

# ── Detections ────────────────────────────────────────────────────
def log_detection(farmer_name, district, image_name, plant_type,
                  detected_class, confidence, severity, is_healthy, model, recommendation):
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO detections
            (farmer_name,district,image_name,plant_type,detected_class,
             confidence,severity,is_healthy,model_used,recommendation)
            VALUES (?,?,?,?,?,?,?,?,?,?)
        """, (farmer_name, district, image_name, plant_type, detected_class,
              confidence, severity, is_healthy, model, recommendation))

def get_detections(limit=500):
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM detections ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()]

# ── Knowledge base ────────────────────────────────────────────────
def search_kb(query: str, lang: str = "bn", limit: int = 5):
    q = f"%{query.lower()}%"
    q_col = f"question_{lang}" if lang in ("bn","en","zh") else "question_bn"
    a_col = f"answer_{lang}" if lang in ("bn","en","zh") else "answer_bn"
    with get_conn() as conn:
        rows = conn.execute(f"""
            SELECT id, category, {q_col} as question, {a_col} as answer, keywords, source
            FROM knowledge_base
            WHERE LOWER(keywords) LIKE ? OR LOWER(question_bn) LIKE ?
               OR LOWER(question_en) LIKE ? OR LOWER({a_col}) LIKE ?
            ORDER BY usage_count DESC LIMIT ?
        """, (q, q, q, q, limit)).fetchall()
        for r in rows:
            conn.execute("UPDATE knowledge_base SET usage_count=usage_count+1 WHERE id=?", (r["id"],))
        return [dict(r) for r in rows]

def get_all_kb():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM knowledge_base ORDER BY category, id").fetchall()]

def add_kb_entry(category, q_bn, a_bn, source, keywords,
                 q_en="", a_en="", q_zh="", a_zh=""):
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO knowledge_base
            (category,question_bn,answer_bn,question_en,answer_en,
             question_zh,answer_zh,source,keywords)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (category, q_bn, a_bn, q_en, a_en, q_zh, a_zh, source, keywords))

def update_kb_entry(entry_id, q_bn, a_bn, category, source, keywords):
    with get_conn() as conn:
        conn.execute("""
            UPDATE knowledge_base
            SET question_bn=?, answer_bn=?, category=?, source=?, keywords=?,
                updated_at=CURRENT_TIMESTAMP
            WHERE id=?
        """, (q_bn, a_bn, category, source, keywords, entry_id))

def delete_kb_entry(entry_id):
    with get_conn() as conn:
        conn.execute("DELETE FROM knowledge_base WHERE id=?", (entry_id,))

# ── Market prices ─────────────────────────────────────────────────
def get_market_prices():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM market_prices ORDER BY id").fetchall()]

def update_market_price(price_id, price_bdt, price_change):
    with get_conn() as conn:
        conn.execute("""
            UPDATE market_prices
            SET price_bdt=?, price_change=?, updated_at=CURRENT_TIMESTAMP
            WHERE id=?
        """, (price_bdt, price_change, price_id))

# ── Stats ─────────────────────────────────────────────────────────
def get_stats():
    with get_conn() as conn:
        today = datetime.date.today().isoformat()
        total_chats   = conn.execute("SELECT COUNT(*) FROM chat_logs WHERE role='user'").fetchone()[0]
        today_chats   = conn.execute(
            "SELECT COUNT(*) FROM chat_logs WHERE role='user' AND DATE(created_at)=?", (today,)).fetchone()[0]
        total_det     = conn.execute("SELECT COUNT(*) FROM detections").fetchone()[0]
        total_farmers = conn.execute("SELECT COUNT(*) FROM farmer_sessions").fetchone()[0]
        today_farmers = conn.execute(
            "SELECT COUNT(*) FROM farmer_sessions WHERE DATE(login_at)=?", (today,)).fetchone()[0]
        kb_count      = conn.execute("SELECT COUNT(*) FROM knowledge_base").fetchone()[0]
        avg_conf_row  = conn.execute("SELECT AVG(confidence) FROM detections").fetchone()[0]
        avg_conf      = round((avg_conf_row or 0) * 100, 1)
        return {
            "total_chats": total_chats,
            "today_chats": today_chats,
            "total_detections": total_det,
            "total_farmers": total_farmers,
            "today_farmers": today_farmers,
            "kb_count": kb_count,
            "avg_confidence": avg_conf,
        }

# ── Activity log ──────────────────────────────────────────────────
def log_activity(action, actor, details=""):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO activity_log (action,actor,details) VALUES (?,?,?)",
            (action, actor, details))

def get_activity_log(limit=100):
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM activity_log ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()]

def get_all_admins():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT id,username,email,created_at,last_login FROM admins ORDER BY id").fetchall()]
