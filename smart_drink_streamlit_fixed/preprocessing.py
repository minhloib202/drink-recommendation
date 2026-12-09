from pathlib import Path
import pandas as pd
import gzip
from io import BytesIO
from zipfile import is_zipfile
PATH=Path(__file__).parent/'data'/'drinks.xlsx'
def load_data(path=PATH):
    path = Path(path)
    raw = path.read_bytes()
    if raw.startswith(b'\x1f\x8b'):
        raw = gzip.decompress(raw)
    if not is_zipfile(BytesIO(raw)):
        raise ValueError(f'{path.name}: không phải workbook XLSX hợp lệ. Hãy tải lại file Excel gốc, không đổi đuôi CSV/ZIP thành XLSX.')
    with pd.ExcelFile(BytesIO(raw), engine='openpyxl') as workbook:
        required = ['Loại đồ uống', 'Người dùng', 'Tương tác']
        missing = [name for name in required if name not in workbook.sheet_names]
        if missing:
            raise ValueError(f'Thiếu sheet {missing}. Các sheet hiện có: {workbook.sheet_names}')
        d, u, t = [workbook.parse(name) for name in required]
    d.columns=['item','name','category','flavor','sweet','caffeine','calories','price','period']
    u.columns=['user','segment','age','sweet','caffeine','budget','period']
    t.columns=['event','user','item','period','rating','liked','time']
    t['time']=pd.to_datetime(t.time,errors='raise')
    assert d.item.is_unique and u.user.is_unique and t.event.is_unique
    assert t.item.isin(d.item).all() and t.user.isin(u.user).all()
    assert t.rating.between(1,5).all() and t.liked.isin([0,1]).all()
    return d,u,t.sort_values('time').reset_index(drop=True)
