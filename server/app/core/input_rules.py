import re
from pydantic import model_validator
from .validation import PHONE_RE, EMAIL_RE, PASSWORD_RE, find_sensitive_word

class InputRules:
    @model_validator(mode='after')
    def validate_fields(self):
        fields = self.model_fields_set
        required = {'title','real_name','organization_name','organization_type','resource_type','status','role'}
        limits = {'real_name':20,'phone':20,'email':128,'organization_name':50,'address':255,
                  'introduction':2000,'public_phone':32,'private_phone':32,'contact_name':64,'contact_phone':32,'remark':255}
        choices = {'organization_type':{'GOVERNMENT','INSTITUTION','ENTERPRISE','OTHER'},
                   'role':{'ADMIN','TEACHER','STUDENT','LIAISON'}}
        for k in fields:
            v = getattr(self,k,None)
            if k in required and (v is None or (isinstance(v,str) and not v.strip())):
                raise ValueError(f'{k} 不能为空')
            if isinstance(v,str):
                if k not in {'password','old_password','new_password'}:
                    v=v.strip(); setattr(self,k,v)
                if k in {'description','requirements','introduction'} and re.search(r'(?<!\d)1[3-9]\d{9}(?!\d)',v):
                    raise ValueError('公开内容请勿填写个人手机号，请使用受保护联系方式字段')
                if k in limits and len(v)>limits[k]: raise ValueError(f'{k} 长度超限')
                if k in {'real_name','organization_name'}:
                    if len(v)<2 or find_sensitive_word(v) or (k=='real_name' and (v.isdigit() or not re.search(r'[A-Za-z\u4e00-\u9fff]',v))): raise ValueError(f'{k} 不符合规范')
                if k in {'phone','contact_phone','private_phone'} and v and not PHONE_RE.fullmatch(v):
                    raise ValueError(f'{k} 手机号格式不正确')
                if k=='email' and v and not EMAIL_RE.fullmatch(v): raise ValueError('邮箱格式不正确')
                if k in {'password','new_password'}:
                    if not PASSWORD_RE.fullmatch(v) or len(v.encode('utf-8'))>72:
                        raise ValueError('密码需6至64字符、包含字母和数字，且UTF-8不超过72字节')
                if k in choices and v not in choices[k]: raise ValueError(f'{k} 类型非法')
        return self
