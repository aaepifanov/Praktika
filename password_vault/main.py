'''Точка входа программы.

Запуск:
    python main.py --action list
    python main.py --action add --service github --login user
'''
import sys
from vault.cli import main

if __name__ == "__main__":
    sys.exit(main())