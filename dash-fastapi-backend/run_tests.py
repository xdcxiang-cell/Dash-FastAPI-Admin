import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pytest


if __name__ == "__main__":
    # 运行测试用例
    result = pytest.main(["module_conversation/test_conversation.py", "-v"])
    sys.exit(result)
