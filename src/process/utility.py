import html
from datetime import datetime
from aiogram import types


def escape_dict(unsafe: dict) -> dict:
    """
    Escapes HTML in dict values
    """
    for k, v in unsafe.items():
        if isinstance(v, dict):
            unsafe[k] = escape_dict(unsafe[k])
        else:
            if isinstance(v, str):
                unsafe[k] = html.escape(v)

    return unsafe


def tree_display(input_dict: dict, depth: int = 0) -> str:
    """
    Displays the dict in a treefied format

    :param input_dict: python dict to be treefied
    :param depth: depth to start at for the dict
    :return: treefied message
    """

    FINAL_CHAR = '  └ '
    ENTRY_CHAR = '  ├ '
    SKIP_CHAR = '  ┊ '
    KEY_CHAR = ': '
    NEWLINE_CHAR = '\n'

    # if depth == 0:
    #     out_str = "Message\n"
    # else:
    #     out_str = ""
    out_str = ""

    if type(input_dict) is dict:
        final_index = len(input_dict) - 1
        current_index = 0

        for key, value in input_dict.items():
            for _ in range(0, depth):
                out_str += SKIP_CHAR

            if current_index == final_index:
                out_str += FINAL_CHAR
            else:
                out_str += ENTRY_CHAR
                current_index += 1

            if type(value) is dict:
                out_str = out_str \
                        + "<b>" + key + "</b>" \
                        + NEWLINE_CHAR \
                        + tree_display(value, depth+1)
            else:
                out_str = out_str \
                        + "<b>" + key + "</b>" \
                        + KEY_CHAR \
                        + tree_display(value, depth+1) \
                        + NEWLINE_CHAR
    else:
        out_str = str(input_dict)

    return out_str


def clean_message(message: types.Message) -> dict:
    clean_dict = {}
    if message.from_user:
        clean_dict['from'] = {
            'id': message.from_user.id,
            'first_name': message.from_user.first_name,
            'last_name': message.from_user.last_name,
            'username': message.from_user.username,
            'language_code': message.from_user.language_code
        }

    if message.forward_from:
        clean_dict['forward_from'] = {
            'id': message.forward_from.id,
            'first_name': message.forward_from.first_name,
            'last_name': message.forward_from.last_name,
            'username': message.forward_from.username,
            'language_code': message.forward_from.language_code
        }

    clean_dict['text'] = message.text

    return clean_dict


from datetime import datetime

def time_format(value, fmt='%Y-%m-%d') -> str:
    """
    Преобразует входное значение (timestamp в секундах/миллисекундах или ISO-дату)
    в строку с датой указанного формата.
    """
    if isinstance(value, str):
        # Если это уже строка формата "YYYY-MM-DD"
        try:
            dt = datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            return value  # если строка в другом формате — возвращаем как есть
    elif isinstance(value, (int, float)):
        # Если это число
        # Проверим: миллисекунды или секунды
        if value > 1e12:  # миллисекунды
            value = value / 1000
        dt = datetime.fromtimestamp(value)
    else:
        raise TypeError(f"Unsupported type for time_format: {type(value)}")

    return dt.strftime(fmt)
