from datetime import datetime, timezone
import re

def _utc(value):
    if isinstance(value,datetime):
        return value.replace(tzinfo=timezone.utc).isoformat().replace('+00:00','Z')
    if isinstance(value,dict): return {k:_utc(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)): return [_utc(v) for v in value]
    if isinstance(value,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?',value): return value+'Z'
    return value
def success(data=None,msg='操作成功'):
    return {'code':0,'msg':msg,'data':_utc(data)}
def fail(code,msg,data=None):
    return {'code':code,'msg':msg,'data':_utc(data)}
