from app.core.time import utcnow
"""编号生成器：前缀 + 14 位时间戳 + 4 位随机数，唯一约束兜底。"""
import random
from datetime import datetime


def gen_code(prefix: str) -> str:
    ts = utcnow().strftime("%Y%m%d%H%M%S")
    rnd = random.randint(1000, 9999)
    return f"{prefix}{ts}{rnd}"


def gen_user_code() -> str:
    return gen_code("U")


def gen_org_code() -> str:
    return gen_code("ORG")


def gen_resource_code() -> str:
    return gen_code("R")


def gen_achievement_code() -> str:
    return gen_code("ACH")


def gen_application_code() -> str:
    return gen_code("APP")
