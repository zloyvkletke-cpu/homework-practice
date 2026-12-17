"""Грамматика и парсер для учебного конфигурационного языка."""
from lark import Lark, Transformer, v_args

GRAMMAR = r"""
    start: statement*
    ?statement: const_def | eval_expr
    const_def: "(" "def" NAME value ")" ";"
    eval_expr: "|" NAME "|"
    
    value: NUMBER | array
    
    array: "list" "(" [value ("," value)*] ")"
    
    NAME: /[_a-zA-Z]+/
    NUMBER: /[0-9]+\.[0-9]*/
    
    COMMENT: /\*>.*/ | /\{[\s\S]*?\}/
    
    %import common.WS
    %ignore WS
    %ignore COMMENT
"""

class ConfigTransformer(Transformer):
    """Трансформер для вычисления констант и построения дерева."""

    def __init__(self):
        """Инициализирует таблицу констант и результатов."""
        super().__init__()
        self.constants = {}
        self.results = {}

    def start(self, children):
        """Возвращает сам трансформер, чтобы был доступ к .results."""
        return self

    def value(self, children):
        """Преобразует токен NUMBER в float, массив не меняет."""
        item = children[0]
        if isinstance(item, str):
            return float(item)
        return item

    @v_args(inline=True)
    def array(self, *items):
        """Создает список значений для массива."""
        return [item for item in items if item is not None]

    @v_args(inline=True)
    def const_def(self, name, value):
        """Сохраняет константу в таблицу."""
        self.constants[str(name)] = value

    @v_args(inline=True)
    def eval_expr(self, name):
        """Вычисляет константу и сохраняет результат."""
        name_str = str(name)
        if name_str not in self.constants:
            raise ValueError(f"Константа '{name_str}' не объявлена")
        self.results[name_str] = self.constants[name_str]


def create_parser():
    """Создает экземпляр парсера Lark."""
    return Lark(GRAMMAR, parser='lalr', transformer=ConfigTransformer())