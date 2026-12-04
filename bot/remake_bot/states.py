from aiogram.fsm.state import State, StatesGroup


class Client(StatesGroup):
    ask_master = State()


class Calc(StatesGroup):
    current = State()   # ждём фото волос сейчас
    desired = State()   # ждём фото желаемого результата или пример
    params = State()    # длина / густота / прошлое окрашивание кнопками


class Admin(StatesGroup):
    reply = State()
