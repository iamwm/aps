# Sphinx配置文件

import os
import sys
sys.path.insert(0, os.path.abspath('..'))

# 项目信息
project = 'APS'
copyright = '2024, Your Name'
author = 'Your Name'
release = '0.1.0'

# 扩展
extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.viewcode',
    'sphinx.ext.napoleon',
    'sphinx.ext.intersphinx',
]

# 模板路径
templates_path = ['_templates']

# 排除模式
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

# HTML主题
html_theme = 'sphinx_rtd_theme'

# HTML静态文件路径
html_static_path = ['_static']
