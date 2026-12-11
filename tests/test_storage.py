from message_masterr.storage import categorize, safe_filename, save_file


def test_categorize():
    assert categorize("估驗計價單.PDF") == "pdf"
    assert categorize("施工日誌-1131201.xlsx") == "excel"
    assert categorize("函稿.docx") == "word"
    assert categorize("照片.jpg") == "image"
    assert categorize("資料.zip") == "archive"
    assert categorize("noext") == "other"


def test_safe_filename_strips_paths_and_unsafe_chars():
    assert safe_filename("../../etc/passwd") == "passwd"
    assert safe_filename("C:\\Users\\a\\竣工圖.pdf") == "竣工圖.pdf"
    assert safe_filename('a:b*c?.pdf') == "a_b_c_.pdf"
    assert safe_filename("..") == "unnamed"


def test_save_file_uses_taipei_date_and_category(tmp_path):
    # 2026-12-10 16:30 UTC 是台北時間 2026-12-11 00:30
    ts = 1796920200000
    path = save_file(tmp_path, "123", "結算明細表.xlsx", b"data", ts)
    assert path == tmp_path / "2026-12-11" / "excel" / "123_結算明細表.xlsx"
    assert path.read_bytes() == b"data"
