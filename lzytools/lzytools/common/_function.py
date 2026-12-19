import inspect
from datetime import datetime

"""----------逻辑函数----------"""


def _get_function_info(mode: str = 'current') -> tuple[str | None, str | None, str | None]:
    """获取当前运行/上个运行的函数的信息
    :param mode: 'current'（调用当前函数）或 'last'（调用者的函数）
    :return: (调用时间, 函数名, 函数文件路径)；模式无效或栈深度不足时返回 (None, None, None)
    """
    # 验证 mode 参数
    if mode not in ('current', 'last'):
        return (None, None, None)

    try:
        # 获取当前调用栈
        stack = inspect.stack()

        # mode='current' 时获取直接调用 _get_function_info 的函数（栈索引1）
        # mode='last' 时获取调用者的调用者（栈索引2）
        target_index = 1 if mode == 'current' else 2

        # 栈深度不足
        if len(stack) <= target_index:
            return (None, None, None)

        # 获取目标栈帧
        frame_info = stack[target_index]

        # 获取调用时间（当前时间，格式化为字符串）
        call_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]

        # 获取函数名和文件路径
        function_name = frame_info.function
        file_path = frame_info.filename

        return (call_time, function_name, file_path)

    except Exception:
        return (None, None, None)
    finally:
        # 避免循环引用导致内存泄漏
        try:
            del stack
        except Exception:
            pass


def _get_subclasses(cls: type) -> list[type]:
    """获取所有子类对象（深度优先，遍历顺序与递归实现一致）
    :return: 子类对象列表"""
    subclasses: list[type] = []
    stack = list(reversed(cls.__subclasses__()))
    while stack:
        subclass = stack.pop()
        subclasses.append(subclass)
        stack.extend(reversed(subclass.__subclasses__()))
    return subclasses


"""----------调用函数----------"""


def print_function_info(mode: str = 'current') -> None:
    """打印当前运行/上个运行的函数的信息
    :param mode: 'current' 或 'last'
    """
    print(*_get_function_info(mode))


def get_function_info(mode: str = 'current') -> tuple[str | None, str | None, str | None]:
    """获取当前运行/上个运行的函数的信息
    :param mode: 'current' 或 'last'
    :return: (调用时间, 函数名, 函数文件路径)
    """
    return _get_function_info(mode)


def get_subclasses(cls: type) -> list[type]:
    """获取所有子类对象
    :return: 子类对象列表"""
    return _get_subclasses(cls)
