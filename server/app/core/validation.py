"""注册信息校验规则：单一事实来源。

所有格式/长度/敏感词规则集中在此，前端校验与其保持一致。
后续扩充敏感词库，只需在 SENSITIVE_WORDS 列表里加词即可。
"""
import re

# 用户名：3-20 位，仅字母/数字/下划线
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")

# 密码：至少 6 位，且同时含字母和数字
PASSWORD_RE = re.compile(r"^(?=.*[A-Za-z])(?=.*\d).{6,64}$")

# 手机号：11 位中国大陆手机号
PHONE_RE = re.compile(r"^1[3-9]\d{9}$")

# 邮箱：宽松格式
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# 姓名：不能是纯数字或纯符号
PURE_NUMBER_RE = re.compile(r"^\d+$")
PURE_SYMBOL_RE = re.compile(r"^[^\u4e00-\u9fa5A-Za-z0-9]+$")

# 长度限制
REAL_NAME_MIN, REAL_NAME_MAX = 2, 20
ORG_NAME_MIN, ORG_NAME_MAX = 2, 50

# 敏感词库（后续扩充只需在此列表加词）
SENSITIVE_WORDS = [
    "傻逼", "傻叉", "妈的", "草泥马", "操你", "操你妈", "去死", "废物",
    "白痴", "脑残", "滚蛋", "狗日的", "王八蛋", "贱人", "畜生", "混蛋",
    "fuck", "shit", "bitch", "asshole", "idiot", "stupid",
]


def find_sensitive_word(text: str) -> str | None:
    """命中敏感词返回该词本身，未命中返回 None。"""
    if not text:
        return None
    lower = text.lower()
    for word in SENSITIVE_WORDS:
        if word.lower() in lower:
            return word
    return None
