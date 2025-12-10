from enum import Enum


class BusinessType(Enum):
    """
    业务类型
    """
    OTHER = '0', '其他'
    INSERT = '1', '新增'
    UPDATE = '2', '修改'
    DELETE = '3', '删除'
    GRANT = '4', '授权'
    EXPORT = '5', '导出'
    IMPORT = '6', '导入'
    FORCE = '7', '强退'
    GENERATE_CODE = '8', '生成代码'
    CLEAN = '9', '清空数据'

    def __new__(cls, value, desc):
        obj = object.__new__(cls)
        obj._value_ = value
        obj.desc = desc
        return obj
