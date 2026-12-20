try:
    import pytest
except ImportError:
    pytest = None

from tra_cuu_chuyen import TripLedger, fare_message, money


def test_get_existing_code_tra_cuu_dung():
    ledger = TripLedger()
    ledger.put("CX0001", 125000)
    assert ledger.get("CX0001") == 125000


def test_get_missing_code_tra_default():
    ledger = TripLedger()
    assert ledger.get("CX0099", -1) == -1


def test_get_free_trip_tra_0_khong_phai_none():
    ledger = TripLedger()
    ledger.put("CX0009", 0)
    assert ledger.get("CX0009") == 0


def test_fare_message_free_trip_hien_0_dong():
    ledger = TripLedger()
    ledger.put("CX0009", 0)
    assert fare_message(ledger, "CX0009") == "Chuyến CX0009: 0đ"


def test_fare_message_missing_code():
    ledger = TripLedger()
    assert fare_message(ledger, "CX0099") == "Không tìm thấy chuyến CX0099"


if __name__ == "__main__":
    test_get_existing_code_tra_cuu_dung()
    test_get_missing_code_tra_default()
    test_get_free_trip_tra_0_khong_phai_none()
    test_fare_message_free_trip_hien_0_dong()
    test_fare_message_missing_code()
    print("5/5 test xanh")
