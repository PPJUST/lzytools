import numpy

from ._convert import _resize_numpy_image

# 统一的尺寸
DEFAULT_TARGET_SIZE: tuple[int, int] = (256, 256)
# SSIM 计算固定常数
C1: float = (0.01 * 255) ** 2
C2: float = (0.03 * 255) ** 2

"""----------逻辑函数----------"""


def _convert_to_gray_image(numpy_image: numpy.ndarray) -> numpy.ndarray:
    """将彩色 numpy 图片对象转为单通道灰度图。"""
    if numpy_image.ndim == 2:
        return numpy_image
    channel_count = numpy_image.shape[2]
    if channel_count in (1, 2):
        return numpy_image[:, :, 0]
    # 使用常见亮度权重转为灰度图，忽略 alpha 通道
    weights = numpy.array([0.299, 0.587, 0.114], dtype=numpy.float32)
    return numpy_image[:, :, :3].astype(numpy.float32) @ weights


def _calc_ssim(numpy_image_1: numpy.ndarray, numpy_image_2: numpy.ndarray) -> float:
    """计算两个 numpy 图片对象的 SSIM 相似值。
    :param numpy_image_1: numpy 图片对象
    :param numpy_image_2: numpy 图片对象
    :return: SSIM 相似值，范围 0~1
    """
    # 入参校验
    if not isinstance(numpy_image_1, numpy.ndarray) or not isinstance(numpy_image_2, numpy.ndarray):
        raise TypeError('输入必须为 numpy.ndarray 类型的图片对象')
    if numpy_image_1.ndim not in (2, 3) or numpy_image_2.ndim not in (2, 3):
        raise ValueError('图片维度不合法，仅支持 (H,W) 灰度图 或 (H,W,C) 彩色图')

    # 统一尺寸并转为 float32，避免 uint8 溢出
    width, height = DEFAULT_TARGET_SIZE
    image_1 = _resize_numpy_image(numpy_image_1, width, height).astype(numpy.float32)
    image_2 = _resize_numpy_image(numpy_image_2, width, height).astype(numpy.float32)

    # 统一通道数：灰度图与彩色图对比时，将两边都转为灰度图
    if image_1.ndim != image_2.ndim or (image_1.ndim == 3 and image_1.shape[2] != image_2.shape[2]):
        image_1 = _convert_to_gray_image(image_1)
        image_2 = _convert_to_gray_image(image_2)
    elif image_1.ndim == 3 and image_1.shape[2] == 1:
        image_1 = image_1[:, :, 0]
        image_2 = image_2[:, :, 0]

    # 按通道分别计算 SSIM 后取平均
    if image_1.ndim == 2:
        channel_pairs = [(image_1, image_2)]
    else:
        channel_pairs = [(image_1[:, :, i], image_2[:, :, i]) for i in range(image_1.shape[2])]

    ssim_values: list[float] = []
    for channel_1, channel_2 in channel_pairs:
        mean_1 = float(numpy.mean(channel_1))
        mean_2 = float(numpy.mean(channel_2))
        var_1 = float(numpy.var(channel_1))
        var_2 = float(numpy.var(channel_2))
        # 与 numpy.var 统一使用 ddof=0，同时避免 numpy.cov 构造协方差矩阵
        covar = float(numpy.mean((channel_1 - mean_1) * (channel_2 - mean_2)))

        numerator = (2 * mean_1 * mean_2 + C1) * (2 * covar + C2)
        denominator = (mean_1 ** 2 + mean_2 ** 2 + C1) * (var_1 + var_2 + C2)
        ssim_values.append(numerator / denominator)

    return float(numpy.clip(numpy.mean(ssim_values), 0.0, 1.0))


"""----------调用函数----------"""


def calc_ssim(numpy_image_1: numpy.ndarray, numpy_image_2: numpy.ndarray) -> float:
    """计算两个 numpy 图片对象的 SSIM 相似值。
    :param numpy_image_1: numpy 图片对象
    :param numpy_image_2: numpy 图片对象
    :return: SSIM 相似值，范围 0~1
    """
    return _calc_ssim(numpy_image_1, numpy_image_2)
