"""
万年历服务 - 农历/公历转换、每日宜忌、中国传统节日与公历节日
移植自 calendar-project
"""
import math
import calendar
from datetime import date, datetime, timedelta
from lunardate import LunarDate
from icalendar import Calendar, Event

# ─── 基础数据 ───────────────────────────────────────────────────

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
LUNAR_MONTH_NAMES = {1: "正", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六",
                     7: "七", 8: "八", 9: "九", 10: "十", 11: "冬", 12: "腊"}
LUNAR_DAYS = "初十廿三"
NUM_CN = "一二三四五六七八九十"

# 建除十二神及对应宜忌（扩展版）
OFFICERS = ["建", "除", "满", "平", "定", "执", "破", "危", "成", "收", "开", "闭"]
YI_MAP = {
    "建": ["出行", "交易", "立券", "纳财", "栽种", "牧养"],
    "除": ["沐浴", "求医", "治病", "扫舍", "修饰垣墙", "平治道涂"],
    "满": ["祭祀", "祈福", "开市", "交易", "立券", "纳财", "栽种", "进人口",
           "入宅", "移徙", "安床", "开光", "出火", "拆卸", "安门", "修造",
           "纳采", "订盟", "挂匾"],
    "平": ["修造", "动土", "祭祀", "沐浴", "入殓", "破土", "安葬", "启攒",
           "除服", "成服", "嫁娶", "祈福", "求嗣", "安床", "扫舍", "作灶",
           "整手足甲", "补垣", "移柩"],
    "定": ["嫁娶", "开市", "祭祀", "祈福", "求嗣", "开光", "出行", "解除",
           "动土", "起基", "置产", "栽种", "入殓", "移柩", "开生坟", "破土",
           "启攒", "安葬", "除服", "成服", "上梁", "安门", "纳财", "纳畜",
           "造畜椆栖", "冠笄", "进人口", "安床", "经络", "牧养", "畋猎", "放水"],
    "执": ["守旧", "捕猎", "祭祀", "解除", "裁衣", "理发", "安床", "作灶",
           "造畜椆栖", "放水", "筑堤", "补垣", "塞穴", "整手足甲", "扫舍",
           "开光", "拆卸", "修造", "动土", "竖柱", "安门", "牧养", "安葬",
           "修坟", "破土", "移柩", "出行", "伐木", "出火", "上梁", "合脊"],
    "破": ["拆卸", "求医", "治病", "破屋", "坏垣", "余事勿取", "祭祀", "出行",
           "裁衣", "冠笄", "会亲友", "造畜椆栖", "嫁娶", "竖柱", "上梁", "移徙",
           "纳财", "纳畜", "纳采", "订盟", "沐浴", "理发", "安床", "除服",
           "成服", "启攒", "移柩", "安葬", "开生坟"],
    "危": ["出行", "祈福", "嫁娶", "纳采", "订盟", "祭祀", "求嗣", "开光",
           "出火", "拆卸", "修造", "动土", "进人口", "入宅", "移徙", "安床",
           "上梁", "合脊", "放水", "掘井", "破土", "移柩", "谢土", "除服",
           "成服", "解除", "修饰垣墙", "平治道涂", "造畜椆栖", "余事勿取",
           "开市", "入宅", "出火", "修造", "安床"],
    "成": ["嫁娶", "开市", "入学", "祭祀", "祈福", "求嗣", "开光", "解除",
           "进人口", "入宅", "移徙", "出火", "安床", "交易", "立券", "挂匾",
           "纳财", "会亲友", "理发", "入殓", "移柩", "安葬", "启攒", "作灶",
           "入殓", "破土", "除服", "成服", "余事勿取"],
    "收": ["纳财", "进货", "祭祀", "祈福", "求嗣", "开光", "出行", "解除",
           "移徙", "伐木", "安床", "纳畜", "出火", "拆卸", "嫁娶", "开市",
           "入宅", "出火", "修造", "祭祀", "破屋", "坏垣", "余事勿取"],
    "开": ["嫁娶", "移徙", "祭祀", "解除", "裁衣", "理发", "安床", "作灶",
           "造畜椆栖", "放水", "筑堤", "补垣", "塞穴", "整手足甲", "扫舍",
           "祈福", "求嗣", "开光", "出行", "上梁", "入宅", "安门", "纳财",
           "纳畜"],
    "闭": ["筑堤", "修坟", "祭祀", "出行", "裁衣", "冠笄", "会亲友",
           "造畜椆栖", "嫁娶", "竖柱", "上梁", "移徙", "纳财", "纳畜",
           "沐浴", "破屋", "坏垣", "余事勿取"],
}
JI_MAP = {
    "建": ["嫁娶", "开市", "安葬", "破土", "行丧", "伐木", "栽种", "造庙"],
    "除": ["出行", "动土", "嫁娶", "入宅", "安床", "祈福", "祭祀", "安葬"],
    "满": ["嫁娶", "移徙", "斋醮", "行丧", "动土", "作灶", "安葬", "破土",
           "入宅", "移徙", "掘井", "理发", "伐木", "交易", "开市", "作灶",
           "安门", "安床"],
    "平": ["嫁娶", "开市", "开光", "栽种", "余事勿取", "嫁娶", "开市", "交易",
           "入宅", "上梁", "出行", "安葬"],
    "定": ["出行", "动土", "作灶", "修坟", "安门", "入宅", "立碑", "安葬",
           "安床", "伐木", "行丧", "破土", "开渠", "祈福", "斋醮", "纳采",
           "订盟", "安葬"],
    "执": ["嫁娶", "移徙", "开光", "会亲友", "掘井", "安门", "栽种",
           "嫁娶", "安葬", "行丧", "词讼", "造桥", "作灶", "破土", "动土",
           "出火", "入宅", "祈福", "祭祀", "安床", "开市", "探病"],
    "破": ["开市", "出行", "动土", "伐木", "作梁", "行丧", "安葬", "开生坟",
           "上梁", "作灶", "伐木", "出行", "安门", "理发", "开市", "入宅",
           "嫁娶", "修坟", "祈福", "动土", "谢土", "上梁"],
    "危": ["嫁娶", "开市", "开仓", "安门", "安葬", "修坟", "作灶", "破土",
           "造庙", "动土", "纳采", "纳畜", "伐木", "置产", "作梁", "行丧",
           "修坟", "立碑", "入学"],
    "成": ["破土", "安葬", "纳畜", "出行", "行丧", "伐木", "栽种", "造庙",
           "造桥", "作灶", "出火", "入宅", "移徙", "安床", "祈福", "上梁",
           "开市", "修坟", "立碑", "入宅", "祭祀", "置产", "补垣", "塞穴"],
    "收": ["出行", "安葬", "修坟", "作灶", "破土", "造庙", "动土", "纳采",
           "纳畜", "伐木", "置产", "作梁", "行丧", "开光", "栽种",
           "伐木", "行丧", "破土", "开渠"],
    "开": ["破土", "安葬", "嫁娶", "开光", "会亲友", "掘井", "安门", "栽种",
           "伐木", "行丧", "破土", "开渠"],
    "闭": ["开市", "出行", "动土", "伐木", "作梁", "行丧", "安葬", "开生坟",
           "嫁娶", "入宅", "上梁", "出行", "安葬"],
}

# 公历节日 (月, 日) → 名称
SOLAR_HOLIDAYS = {
    (1, 1): "元旦", (2, 14): "情人节", (3, 8): "妇女节", (3, 12): "植树节",
    (4, 1): "愚人节", (4, 5): "清明节", (5, 1): "劳动节", (5, 4): "青年节",
    (6, 1): "儿童节", (7, 1): "建党节", (8, 1): "建军节", (9, 10): "教师节",
    (10, 1): "国庆节", (10, 31): "万圣节", (11, 11): "光棍节", (12, 25): "圣诞节",
}

# 农历传统节日 (农历月, 农历日) → 名称
LUNAR_HOLIDAYS = {
    (1, 1): "春节", (1, 15): "元宵节", (2, 2): "龙抬头", (5, 5): "端午节",
    (7, 7): "七夕节", (7, 15): "中元节", (8, 15): "中秋节", (9, 9): "重阳节",
    (12, 30): "除夕", (12, 29): "除夕",
}


# ─── 天文/历法计算 ──────────────────────────────────────────────

def solar_terms(year: int) -> list:
    """计算一年12个「节」的日期（立春、惊蛰、清明、立夏、芒种、小暑、
    立秋、白露、寒露、立冬、大雪、小寒），精度±1天"""
    base = [(2, 4), (3, 6), (4, 5), (5, 6), (6, 6), (7, 7),
            (8, 8), (9, 8), (10, 8), (11, 7), (12, 7), (1, 6)]
    targets = [315, 345, 15, 45, 75, 105, 135, 165, 195, 225, 255, 285]
    result = []
    for i in range(12):
        m, d = base[i]
        yr = year if i < 11 else year + 1
        a = (14 - m) // 12
        y = yr + 4800 - a
        mm = m + 12 * a - 3
        jdn = d + (153 * mm + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045
        T = (jdn - 2451545.0) / 36525.0
        L0 = (280.46646 + 36000.76983 * T) % 360
        M = math.radians((357.52911 + 35999.05029 * T) % 360)
        C = (1.9146 * math.sin(M) + 0.02 * math.sin(2 * M)
             + 0.0003 * math.sin(3 * M))
        lon = (L0 + C) % 360
        diff = (targets[i] - lon + 180) % 360 - 180
        jdn += round(diff / (360 / 365.2422))
        a = jdn + 32044
        b = (4 * a + 3) // 146097
        c = a - 146097 * b // 4
        dd = (4 * c + 3) // 1461
        e = c - 1461 * dd // 4
        m2 = (5 * e + 2) // 153
        day = e - (153 * m2 + 2) // 5 + 1
        month = m2 + 3 - 12 * (m2 // 10)
        y2 = 100 * b + dd - 4800 + m2 // 10
        result.append(date(y2, month, day))
    return result


def day_ganzhi(d: date) -> tuple:
    """计算日干支，返回 (天干索引, 地支索引)"""
    a = (14 - d.month) // 12
    y = d.year + 4800 - a
    m = d.month + 12 * a - 3
    jdn = d.day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045
    idx = (jdn + 49) % 60
    return idx % 10, idx % 12


def year_ganzhi(year: int) -> str:
    """计算年干支"""
    s = (year - 4) % 10
    b = (year - 4) % 12
    return STEMS[s] + BRANCHES[b]


def month_ganzhi(year: int, d: date) -> str:
    """计算月干支（基于节气）"""
    terms = solar_terms(year)
    month_branches = list(range(2, 12)) + [0, 1]
    month_idx = 0
    for i in range(11, -1, -1):
        if d >= terms[i]:
            month_idx = i
            break
    y_stem = (year - 4) % 10
    m_stem = (y_stem * 2 + 2 + month_idx) % 10
    m_branch = month_branches[month_idx]
    return STEMS[m_stem] + BRANCHES[m_branch]


def jianchu(d: date) -> dict:
    """计算当日建除十二神及宜忌"""
    year = d.year
    terms = solar_terms(year)
    jie_idx = 0
    for i in range(11, -1, -1):
        if d >= terms[i]:
            jie_idx = i
            break
    month_b = (jie_idx + 2) % 12
    _, day_b = day_ganzhi(d)
    offset = (day_b - month_b) % 12
    officer = OFFICERS[offset]
    return {"officer": officer, "yi": YI_MAP.get(officer, [])[:4], "ji": JI_MAP.get(officer, [])[:4]}


# ─── 农历转换 ───────────────────────────────────────────────────

def to_lunar(d: date) -> dict:
    """公历转农历"""
    try:
        ld = LunarDate.fromSolarDate(d.year, d.month, d.day)
        m_num = ld.month % 100
        ms = ("闰" if ld.month > 100 else "") + LUNAR_MONTH_NAMES[m_num] + "月"
        if ld.day <= 10:
            ds = "初" + NUM_CN[ld.day - 1]
        elif ld.day < 20:
            ds = "十" + NUM_CN[ld.day - 11]
        elif ld.day == 20:
            ds = "二十"
        elif ld.day < 30:
            ds = "廿" + NUM_CN[ld.day - 21]
        else:
            ds = "三十"
        return {"month": ld.month, "day": ld.day, "month_str": ms, "day_str": ds,
                "full": f"{ms}{ds}", "year_gz": year_ganzhi(gz_year_for_date(d))}
    except Exception:
        return {"month": 0, "day": 0, "month_str": "", "day_str": "", "full": "", "year_gz": ""}


def find_traditional_holiday(d: date):
    """查找农历传统节日"""
    try:
        ld = LunarDate.fromSolarDate(d.year, d.month, d.day)
        m, day = ld.month, ld.day
        name = LUNAR_HOLIDAYS.get((m, day))
        if not name and m > 100:
            name = LUNAR_HOLIDAYS.get((m % 100, day))
        return name
    except Exception:
        return None


# ─── 日历生成 ────────────────────────────────────────────────────

def gz_year_for_date(d: date) -> int:
    """获取干支纪年（以立春为界）"""
    terms = solar_terms(d.year)
    return d.year - 1 if d < terms[0] else d.year


def day_info(d: date) -> dict:
    """获取单日完整信息"""
    lunar = to_lunar(d)
    jc = jianchu(d)
    holiday = SOLAR_HOLIDAYS.get((d.month, d.day)) or find_traditional_holiday(d)
    y_stem, _ = day_ganzhi(d)
    gy = gz_year_for_date(d)
    return {
        "date": d, "day": d.day, "weekday": d.weekday(),
        "lunar_day": lunar["day_str"], "lunar_full": lunar["full"],
        "lunar_month": lunar["month_str"],
        "holiday": holiday, "yi": jc["yi"], "ji": jc["ji"],
        "officer": jc["officer"],
        "year_gz": year_ganzhi(gy),
        "month_gz": month_ganzhi(d.year, d),
        "day_gz": STEMS[y_stem] + BRANCHES[day_ganzhi(d)[1]],
        "is_today": d == date.today(),
        "is_current_month": True,
    }


def gen_month(year: int, month: int) -> list:
    """生成一个月日历网格 (周一开始)"""
    first = date(year, month, 1)
    days_in = calendar.monthrange(year, month)[1]
    start_wd = first.weekday()
    rows, row = [], [None] * start_wd
    for d in range(1, days_in + 1):
        dt = date(year, month, d)
        row.append(day_info(dt))
        if len(row) == 7:
            rows.append(row)
            row = []
    if row:
        row.extend([None] * (7 - len(row)))
        rows.append(row)
    return rows


# ─── ICS 日历导出 ────────────────────────────────────────────────

def build_ics(year: int, title: str = "万年历") -> bytes:
    """生成指定年份的 ICS 日历数据（含每日宜忌 + 节日）"""
    cal = Calendar()
    cal.add("prodid", "-//Wannianli//CN")
    cal.add("version", "2.0")
    cal.add("x-wr-calname", title)
    cal.add("x-wr-timezone", "Asia/Shanghai")

    def add_ev(dt, name, prefix="", lunar_day="", yi=None, ji=None):
        ev = Event()
        title_line = f"{prefix}{name}" if prefix else name
        summary = f"{lunar_day} {title_line}" if lunar_day else title_line
        ev.add("summary", summary)
        if yi or ji:
            yi_str = "、".join(yi) if yi else "无"
            ji_str = "、".join(ji) if ji else "无"
            ev.add("description", f"宜\n{yi_str}\n━━━━━━━━━━━━━━\n忌\n{ji_str}")
        ev.add("dtstart", dt)
        ev.add("dtend", dt + timedelta(days=1))
        ev.add("uid", f"{name}-{dt}@wannianli")
        cal.add_component(ev)

    start = date(year, 1, 1)
    end = date(year, 12, 31)
    d = start
    while d <= end:
        jc = jianchu(d)
        lunar = to_lunar(d)
        holiday = SOLAR_HOLIDAYS.get((d.month, d.day)) or find_traditional_holiday(d)
        if holiday:
            prefix = "【传统】" if find_traditional_holiday(d) else ""
            add_ev(d, holiday, prefix=prefix, lunar_day=lunar["day_str"], yi=jc["yi"], ji=jc["ji"])
        else:
            add_ev(d, lunar["day_str"], lunar_day=lunar["month_str"], yi=jc["yi"], ji=jc["ji"])
        d += timedelta(days=1)

    return cal.to_ical()
