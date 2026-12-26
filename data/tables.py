"""宽表、分组、矩阵和网格显式转换。无隐式求平均。"""

import numpy as np
import pandas as pd


def grouped(frame, group, value):
    """按首次出现顺序拆分，保留组内原始行序。"""
    if frame[[group, value]].isna().any().any():
        raise ValueError("分组列和数值列不能缺失")
    return {k: v.to_numpy() for k, v in frame.groupby(group, sort=False, observed=True)[value]}


def matrix(frame, row, column, value):
    """长表转换为完整矩阵，重复单元需先自行选择汇总规则。"""
    if frame.duplicated([row, column]).any():
        raise ValueError("同一坐标存在多条记录，请先汇总")
    if frame[[row, column, value]].isna().any().any():
        raise ValueError("矩阵输入存在缺失")
    m = frame.pivot(index=row, columns=column, values=value)
    if m.isna().any().any():
        raise ValueError("网格不完整")
    return m


def grid(frame, x, y, z):
    m = matrix(frame, y, x, z)
    return m.columns.to_numpy(), m.index.to_numpy(), m.to_numpy()


def repeated(frame, x, columns):
    """返回横坐标和重复测量矩阵，每一行是一轮观测。"""
    return frame[x].to_numpy(), frame[columns].to_numpy().T
