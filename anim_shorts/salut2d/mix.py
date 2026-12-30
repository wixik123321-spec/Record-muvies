"""Звук 2D-версии: та же партитура, что у 3D (../salut3d/mix.py), папка сборки своя.  python3 mix.py [VIDEO.mp4 OUT.mp4]"""
from pathlib import Path
exec(compile((Path(__file__).resolve().parent.parent / "salut3d/mix.py").read_text(), __file__, "exec"))
