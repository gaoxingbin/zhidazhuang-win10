"""Regression for Inno Setup uninstaller rollover during isolated upgrade checks."""
from pathlib import Path
from tempfile import TemporaryDirectory


def exercise(select):
    with TemporaryDirectory() as temp:
        install = Path(temp) / '安全验收安装目录'
        install.mkdir()
        try:
            select(install)
            assert False, 'Application precondition did not stop unsafe uninstall'
        except RuntimeError as error:
            assert 'application missing' in str(error)
        (install / 'ZhiDaZhuang16.exe').touch()
        try:
            select(install)
            assert False, 'Missing uninstaller precondition failed'
        except RuntimeError as error:
            assert 'uninstaller missing' in str(error)
        for number in (0, 1, 2):
            (install / f'unins{number:03d}.exe').touch()
        (install / 'unins000.dat').touch()
        assert select(install).name == 'unins000.exe', 'Do not select unmatched newer executable'
        (install / 'unins001.dat').touch()
        assert select(install).name == 'unins001.exe', 'Inno reinstall may write unins001'
        (install / 'unins002.dat').touch()
        assert select(install).name == 'unins002.exe', 'Choose latest fully paired uninstaller'
        (install / 'unins1000.exe').touch()
        (install / 'unins1000.dat').touch()
        assert select(install).name == 'unins002.exe', 'Ignore nonstandard candidates'


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'build'))
    from windows_crossversion import select_isolated_uninstaller
    exercise(select_isolated_uninstaller)
    print('Isolated Inno Setup uninstaller rollover regression passed')
