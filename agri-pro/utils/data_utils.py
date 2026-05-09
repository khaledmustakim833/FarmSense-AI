"""
data_utils.py — Weather simulation & market price helpers
"""
import datetime

DISTRICTS_BD = {
    "bn": ["চট্টগ্রাম","ঢাকা","সিলেট","রাজশাহী","বরিশাল","রংপুর","খুলনা","ময়মনসিংহ",
           "কুমিল্লা","নোয়াখালী","ফেনী","লক্ষ্মীপুর","চাঁদপুর","ব্রাহ্মণবাড়িয়া",
           "বান্দরবান","রাঙামাটি","খাগড়াছড়ি","কক্সবাজার","হবিগঞ্জ","মৌলভীবাজার",
           "সুনামগঞ্জ","নারায়ণগঞ্জ","গাজীপুর","মানিকগঞ্জ","মুন্সীগঞ্জ","কিশোরগঞ্জ",
           "নরসিংদী","টাঙ্গাইল","শরীয়তপুর","মাদারীপুর","গোপালগঞ্জ","ফরিদপুর"],
    "en": ["Chittagong","Dhaka","Sylhet","Rajshahi","Barishal","Rangpur","Khulna","Mymensingh",
           "Cumilla","Noakhali","Feni","Lakshmipur","Chandpur","Brahmanbaria",
           "Bandarban","Rangamati","Khagrachhari","Cox's Bazar","Habiganj","Moulvibazar",
           "Sunamganj","Narayanganj","Gazipur","Manikganj","Munshiganj","Kishoreganj",
           "Narsingdi","Tangail","Shariatpur","Madaripur","Gopalganj","Faridpur"],
    "zh": ["吉大港","达卡","锡尔赫特","拉杰沙希","巴里萨尔","朗布尔","库尔纳","迈门辛",
           "库米拉","诺阿卡利","费尼","拉克斯米普尔","昌德普尔","布拉曼巴里亚",
           "班达尔班","朗格马提","卡格拉查里","科克斯巴扎尔","哈比甘吉","穆尔维巴扎尔",
           "苏纳姆甘吉","纳拉扬甘吉","加济普尔","马尼克甘吉","蒙希甘吉","基肖尔甘吉",
           "纳尔辛迪","坦盖尔","沙里亚特普尔","马达里普尔","戈帕尔甘吉","法里德普尔"],
}

WEATHER_DATA = {
    "Chittagong":    {"t":31,"f":36,"h":78,"w":14,"uv":7,"c":"Partly Cloudy","i":"⛅","rain":30},
    "চট্টগ্রাম":    {"t":31,"f":36,"h":78,"w":14,"uv":7,"c":"আংশিক মেঘলা","i":"⛅","rain":30},
    "Dhaka":         {"t":33,"f":39,"h":72,"w":10,"uv":8,"c":"Sunny","i":"☀️","rain":10},
    "ঢাকা":         {"t":33,"f":39,"h":72,"w":10,"uv":8,"c":"রৌদ্রজ্জ্বল","i":"☀️","rain":10},
    "Sylhet":        {"t":28,"f":32,"h":88,"w":8,"uv":5,"c":"Rainy","i":"🌧️","rain":80},
    "সিলেট":        {"t":28,"f":32,"h":88,"w":8,"uv":5,"c":"বৃষ্টিপূর্ণ","i":"🌧️","rain":80},
    "Rajshahi":      {"t":36,"f":42,"h":58,"w":13,"uv":9,"c":"Hot & Sunny","i":"🌞","rain":5},
    "রাজশাহী":      {"t":36,"f":42,"h":58,"w":13,"uv":9,"c":"গরম ও রৌদ্রজ্জ্বল","i":"🌞","rain":5},
    "Barishal":      {"t":30,"f":35,"h":82,"w":11,"uv":6,"c":"Mostly Cloudy","i":"☁️","rain":50},
    "বরিশাল":       {"t":30,"f":35,"h":82,"w":11,"uv":6,"c":"মেঘলা","i":"☁️","rain":50},
    "Rangpur":       {"t":29,"f":33,"h":76,"w":14,"uv":7,"c":"Partly Cloudy","i":"⛅","rain":25},
    "রংপুর":        {"t":29,"f":33,"h":76,"w":14,"uv":7,"c":"আংশিক মেঘলা","i":"⛅","rain":25},
    "Khulna":        {"t":32,"f":37,"h":80,"w":9,"uv":7,"c":"Humid","i":"🌫️","rain":35},
    "খুলনা":        {"t":32,"f":37,"h":80,"w":9,"uv":7,"c":"আর্দ্র","i":"🌫️","rain":35},
    "Cox's Bazar":   {"t":30,"f":34,"h":84,"w":18,"uv":6,"c":"Coastal Wind","i":"🌊","rain":60},
    "কক্সবাজার":   {"t":30,"f":34,"h":84,"w":18,"uv":6,"c":"উপকূলীয় বায়ু","i":"🌊","rain":60},
}
_DEFAULT_WEATHER = {"t":30,"f":35,"h":75,"w":12,"uv":7,"c":"Partly Cloudy","i":"⛅","rain":30}

def get_weather(district: str) -> dict:
    return WEATHER_DATA.get(district, _DEFAULT_WEATHER)

CROP_CALENDAR = {
    "bn": {
        "Jan":("শীত","boro","❄️"),"Feb":("শীত","boro","❄️"),
        "Mar":("বোরো","boro","🌾"),"Apr":("বোরো","boro","🌾"),
        "May":("আউশ","aus","☀️"),"Jun":("আউশ","aus","☀️"),
        "Jul":("আউশ","aus","☀️"),"Aug":("আমন","aman","🌿"),
        "Sep":("আমন","aman","🌿"),"Oct":("আমন","aman","🌿"),
        "Nov":("আমন","aman","🌿"),"Dec":("শীত","boro","❄️"),
    },
    "en": {
        "Jan":("Winter","boro","❄️"),"Feb":("Winter","boro","❄️"),
        "Mar":("Boro","boro","🌾"),"Apr":("Boro","boro","🌾"),
        "May":("Aus","aus","☀️"),"Jun":("Aus","aus","☀️"),
        "Jul":("Aus","aus","☀️"),"Aug":("Aman","aman","🌿"),
        "Sep":("Aman","aman","🌿"),"Oct":("Aman","aman","🌿"),
        "Nov":("Aman","aman","🌿"),"Dec":("Winter","boro","❄️"),
    },
    "zh": {
        "Jan":("冬季","boro","❄️"),"Feb":("冬季","boro","❄️"),
        "Mar":("博罗","boro","🌾"),"Apr":("博罗","boro","🌾"),
        "May":("阿乌什","aus","☀️"),"Jun":("阿乌什","aus","☀️"),
        "Jul":("阿乌什","aus","☀️"),"Aug":("阿曼","aman","🌿"),
        "Sep":("阿曼","aman","🌿"),"Oct":("阿曼","aman","🌿"),
        "Nov":("阿曼","aman","🌿"),"Dec":("冬季","boro","❄️"),
    },
}

SEASONAL_TIPS = {
    "bn": {
        "aman":[
            ("🌿 আমন যত্ন","কুশি পর্যায়ে ইউরিয়া দিন। মাজরা পোকার জন্য ফেরোমন ট্র্যাপ স্থাপন করুন। AWD পদ্ধতিতে সেচ দিন।"),
            ("🌱 আগাছা দমন","রোপণের ২০-২৫ দিনের মধ্যে আগাছা পরিষ্কার করুন। হাতে বা উইডার দিয়ে করুন।"),
            ("💧 পানি ব্যবস্থাপনা","৫ সেমি পানি থাকলে সেচ দেবেন না। শুকালে ২-৩ সেমি পানি দিন।"),
        ],
        "boro":[
            ("❄️ বীজতলা","নভেম্বর-ডিসেম্বরে বীজতলা তৈরি করুন। রাতে পলিথিন দিয়ে ঢাকুন।"),
            ("🌾 ইউরিয়া প্রয়োগ","তিন ভাগে দিন: রোপণের ১০ দিন পর, কুশি ও থোড় পর্যায়ে।"),
            ("💧 সেচ","বোরো মৌসুমে নিয়মিত সেচ দিন। AWD পদ্ধতি ব্যবহার করুন।"),
        ],
        "aus":[
            ("☀️ আউশ বপন","এপ্রিল-মে মাসে বীজ বপন করুন। সরাসরি বপন পদ্ধতি ব্যবহার করুন।"),
            ("🔥 খরা মোকাবেলা","মাটিতে ফাটল দেখা দিলে সেচ দিন। সকালে সেচ দেওয়া ভালো।"),
            ("🌿 ব্লাস্ট প্রতিরোধ","শীষ বের হওয়ার ৫-১০ দিন আগে ট্রাইসাইক্লাজোল স্প্রে করুন।"),
        ],
    },
    "en": {
        "aman":[
            ("🌿 Aman Care","Apply urea at tillering. Install pheromone traps for stem borer. Use AWD irrigation."),
            ("🌱 Weed Control","Clear weeds within 20-25 days of transplanting. Hand or mechanical weeding."),
            ("💧 Water Mgmt","Don't irrigate if 5cm water remains. Add 2-3cm when dry."),
        ],
        "boro":[
            ("❄️ Seedbed","Prepare seedbed in Nov-Dec. Cover with polythene at night."),
            ("🌾 Urea","Apply in 3 splits: 10 days after transplant, at tillering, at panicle."),
            ("💧 Irrigation","Irrigate regularly in Boro season. Use AWD method."),
        ],
        "aus":[
            ("☀️ Aus Sowing","Sow seeds April-May. Follow direct seeding method."),
            ("🔥 Drought","Irrigate when soil cracks appear. Best to irrigate in morning."),
            ("🌿 Blast","Spray Tricyclazole 5-10 days before heading."),
        ],
    },
    "zh": {
        "aman":[
            ("🌿 阿曼管理","分蘖期施尿素。安装信息素诱捕器。使用AWD灌溉。"),
            ("🌱 除草","移栽后20-25天内除草。手工或机械除草。"),
            ("💧 水分管理","田间有5厘米水时不灌溉。干旱时加2-3厘米。"),
        ],
        "boro":[
            ("❄️ 苗床","11-12月准备苗床。夜间用聚乙烯薄膜覆盖。"),
            ("🌾 尿素","分3次施用：移栽后10天、分蘖期和穗分化期。"),
            ("💧 灌溉","博罗季节定期灌溉。使用AWD方法。"),
        ],
        "aus":[
            ("☀️ 阿乌什播种","4-5月播种。遵循直播方法。"),
            ("🔥 抗旱","出现裂缝时灌溉。早晨灌溉效果最好。"),
            ("🌿 稻瘟病","抽穗前5-10天喷施三环唑。"),
        ],
    },
}
