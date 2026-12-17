"""Tiện ích dùng chung: thời gian, kiểm tra dữ liệu đầu vào."""
import ipaddress
import re
from datetime import datetime, timedelta

from .errors import ValidationError

TS_FMT = "%Y-%m-%d %H:%M:%S"
MAC_RE = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")


def now():
    return datetime.now()


def now_str(dt=None):
    return (dt or now()).strftime(TS_FMT)


def ago_str(**kwargs):
    return now_str(now() - timedelta(**kwargs))


def parse_datetime(value, field="Thời gian"):
    """Chấp nhận 'YYYY-MM-DD HH:MM[:SS]' hoặc dạng ISO có chữ T; trả về chuỗi chuẩn hóa."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field} không được để trống")
    text = value.strip().replace("T", " ")
    for fmt in (TS_FMT, "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(text, fmt).strftime(TS_FMT)
        except ValueError:
            continue
    raise ValidationError(f"{field} không đúng định dạng (YYYY-MM-DD HH:MM)")


def clean_str(data, key, label, required=False, max_len=255, default=None):
    value = data.get(key, default)
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            raise ValidationError(f"{label} không được để trống")
        return default
    if not isinstance(value, str):
        value = str(value)
    value = value.strip()
    if len(value) > max_len:
        raise ValidationError(f"{label} quá dài (tối đa {max_len} ký tự)")
    return value


def clean_int(data, key, label, required=False, minimum=None, maximum=None, default=None):
    value = data.get(key, default)
    if value is None or value == "":
        if required:
            raise ValidationError(f"{label} không được để trống")
        return default
    if isinstance(value, bool):
        raise ValidationError(f"{label} phải là số nguyên")
    try:
        value = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} phải là số nguyên")
    if minimum is not None and value < minimum:
        raise ValidationError(f"{label} phải ≥ {minimum}")
    if maximum is not None and value > maximum:
        raise ValidationError(f"{label} phải ≤ {maximum}")
    return value


def clean_float(data, key, label, required=False, default=None):
    value = data.get(key, default)
    if value is None or value == "":
        if required:
            raise ValidationError(f"{label} không được để trống")
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} phải là số")


def clean_choice(data, key, label, choices, required=True, default=None):
    value = data.get(key, default)
    if value is None or value == "":
        if required:
            raise ValidationError(f"{label} không được để trống")
        return default
    if value not in choices:
        raise ValidationError(f"{label} không hợp lệ (chấp nhận: {', '.join(choices)})")
    return value


def validate_ipv4(value, label="Địa chỉ IP"):
    if not isinstance(value, str):
        raise ValidationError(f"{label} không hợp lệ")
    try:
        ip = ipaddress.IPv4Address(value.strip())
    except ValueError:
        raise ValidationError(f"{label} '{value}' không phải địa chỉ IPv4 hợp lệ")
    return str(ip)


def validate_mac(value, label="Địa chỉ MAC"):
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    if not isinstance(value, str) or not MAC_RE.match(value.strip()):
        raise ValidationError(f"{label} không đúng định dạng (vd: 00:1A:2B:3C:4D:5E)")
    return value.strip().upper().replace("-", ":")


def row_to_dict(row):
    return dict(row) if row is not None else None


def rows_to_list(rows):
    return [dict(r) for r in rows]
