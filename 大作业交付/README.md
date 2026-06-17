# 数理统计 II 大作业交付说明

本目录按课程要求组织为两份大作业，每份均包含报告、源码、数据和运行结果。

## 大作业 1

- 题目：Lasso 回归在翼型自噪声声压预测中的应用
- 方法：Lasso 回归
- 实现语言：Python
- 目录：`大作业1_Lasso回归_Python`
- 运行：在该目录下执行 `python src/run_lasso_airfoil.py`

## 大作业 2

- 题目：Logistic 回归在翼型高噪声状态识别中的应用
- 方法：Logistic 回归
- 实现语言：Matlab
- 目录：`大作业2_Logistic回归_Matlab`
- 运行：在 Matlab 中将当前目录切换到该目录，执行 `run('src/run_logistic_airfoil.m')`

## 数据来源

Airfoil Self-Noise 数据集来自 UCI Machine Learning Repository。该数据集源于 NASA 对 NACA 0012 翼型在消声风洞中的气动与声学实验，包含 1503 条样本、5 个输入变量和 1 个连续声压输出变量。

引用：
Brooks, T., Pope, D., & Marcolini, M. (1989). Airfoil Self-Noise [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5VW2C.

## 提交提示

课程 PDF 要求最终压缩包命名为“姓名+学号+日期(2026****).rar”。由于未提供姓名和学号，本目录未写入个人信息；提交前请将报告封面的姓名、学号占位替换为真实信息，并按教师要求重命名压缩包。
