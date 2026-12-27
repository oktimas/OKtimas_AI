"""XLSX engineering with offline formula recalculation.

The upstream demo shells out to LibreOffice for recalculation. OKTIMAS ships a
small spreadsheet evaluator so workbooks can be validated on machines without
Excel or LibreOffice.
"""
import re
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import column_index_from_string, get_column_letter

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_OUT_DIR = _PROJECT_ROOT / "output" / "documents"
_BLOCKED_PARTS = {"windows", "program files", "program files (x86)", "system32"}

_INPUT_FONT = Font(color="0000FF")
_LINK_FONT = Font(color="008000")
_EXTERNAL_FONT = Font(color="FF0000")
_ASSUMPTION_FILL = PatternFill("solid", fgColor="FFFF00")
_ERROR_CODES = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#CYCLE!"}
_CELL_RE = re.compile(r"^\$?([A-Z]{1,3})\$?([0-9]{1,7})$")
_SHEET_REF_RE = re.compile(r"^(?:'([^']+)'|([A-Za-z0-9_ .-]+))!\$?([A-Z]{1,3})\$?([0-9]{1,7})$")
_RANGE_RE = re.compile(
    r"^(?:(?:'([^']+)'|([A-Za-z0-9_ .-]+))!)?\$?([A-Z]{1,3})\$?([0-9]{1,7})"
    r":\$?([A-Z]{1,3})\$?([0-9]{1,7})$"
)
_TOKEN_RE = re.compile(
    r'\s*(?:(?P<string>"(?:[^"]|"")*")|(?P<number>[0-9]+(?:\.[0-9]+)?)|(?P<ref>'
    r"(?:'[^']+'|[A-Za-z0-9_ .-]+)!\$?[A-Z]{1,3}\$?[0-9]{1,7}"
    r"|\$?[A-Z]{1,3}\$?[0-9]{1,7})"
    r'|(?P<name>[A-Za-z_][A-Za-z0-9_.]*)'
    r'|(?P<op><=|>=|<>|[-+*/^&<>=%(),:]))'
)


class FormulaError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def _resolve(path, must_exist=False, default_name="oktimas.xlsx"):
    if not str(path or "").strip() and must_exist:
        raise ValueError("XLSX path required")
    candidate = Path(str(path)).expanduser() if path else _DEFAULT_OUT_DIR / default_name
    if not candidate.is_absolute():
        candidate = _PROJECT_ROOT / candidate
    candidate = candidate.resolve()
    if {part.casefold() for part in candidate.parts} & _BLOCKED_PARTS:
        raise ValueError("Refusing to write into a system directory")
    if candidate.suffix.casefold() not in (".xlsx", ".xlsm"):
        candidate = candidate.with_suffix(".xlsx")
    if must_exist and not candidate.is_file():
        raise FileNotFoundError(f"Workbook not found: {candidate}")
    candidate.parent.mkdir(parents=True, exist_ok=True)
    return candidate


def _tokenize(formula):
    tokens = []
    position = 0
    while position < len(formula):
        match = _TOKEN_RE.match(formula, position)
        if not match:
            raise FormulaError("#NAME?")
        position = match.end()
        kind = match.lastgroup
        value = match.group(kind)
        if kind == "string":
            tokens.append(("string", value[1:-1].replace('""', '"')))
        elif kind == "number":
            tokens.append(("number", float(value)))
        elif kind == "ref":
            follow = formula[position:].lstrip()
            if follow.startswith("(") and "!" not in value:
                tokens.append(("name", value.upper()))
            else:
                tokens.append(("ref", value))
        elif kind == "name":
            follow = formula[position:].lstrip()
            if _CELL_RE.match(value.upper()) and not follow.startswith("("):
                tokens.append(("ref", value.upper()))
            else:
                tokens.append(("name", value.upper()))
        else:
            tokens.append(("op", value))
    return tokens


def _split_sheet_ref(text, default_sheet):
    match = _SHEET_REF_RE.match(text)
    if match:
        sheet = match.group(1) or match.group(2)
        return sheet.strip(), f"{match.group(3)}{match.group(4)}"
    return default_sheet, text.replace("$", "")


def _as_number(value):
    if value is None or value == "":
        return 0.0
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if text in _ERROR_CODES:
        raise FormulaError(text)
    try:
        return float(text)
    except ValueError as exc:
        raise FormulaError("#VALUE!") from exc


def _flatten(values):
    out = []
    for item in values:
        if isinstance(item, list):
            out.extend(_flatten(item))
        else:
            out.append(item)
    return out


class _Evaluator:
    def __init__(self, workbook):
        self.workbook = workbook
        self.cache = {}
        self.evaluating = set()

    def sheet(self, name):
        if name not in self.workbook.sheetnames:
            raise FormulaError("#REF!")
        return self.workbook[name]

    def cell_value(self, sheet_name, coord, allow_formula=True):
        key = (sheet_name.casefold(), coord.upper())
        if key in self.cache:
            return self.cache[key]
        if key in self.evaluating:
            raise FormulaError("#CYCLE!")
        sheet = self.sheet(sheet_name)
        value = sheet[coord].value
        if isinstance(value, str) and value.startswith("=") and allow_formula:
            self.evaluating.add(key)
            saved = (
                getattr(self, "tokens", None),
                getattr(self, "index", 0),
                getattr(self, "sheet_name", None),
            )
            try:
                result = self.evaluate(value[1:], sheet_name)
            finally:
                self.tokens, self.index, self.sheet_name = saved
                self.evaluating.discard(key)
        else:
            result = value
        self.cache[key] = result
        return result

    def range_values(self, sheet_name, start, end):
        first = _CELL_RE.match(start)
        last = _CELL_RE.match(end)
        if not first or not last:
            raise FormulaError("#REF!")
        c1 = column_index_from_string(first.group(1))
        r1 = int(first.group(2))
        c2 = column_index_from_string(last.group(1))
        r2 = int(last.group(2))
        if c1 > c2:
            c1, c2 = c2, c1
        if r1 > r2:
            r1, r2 = r2, r1
        values = []
        for row in range(r1, r2 + 1):
            for col in range(c1, c2 + 1):
                coord = f"{get_column_letter(col)}{row}"
                values.append(self.cell_value(sheet_name, coord))
        return values

    def evaluate(self, formula, sheet_name):
        tokens = _tokenize(formula.strip())
        if not tokens:
            raise FormulaError("#VALUE!")
        self.tokens = tokens
        self.index = 0
        self.sheet_name = sheet_name
        result = self._comparison()
        if self.index != len(self.tokens):
            raise FormulaError("#NAME?")
        return self._coerce_result(result)

    @staticmethod
    def _coerce_result(value):
        if isinstance(value, float) and value.is_integer():
            return int(value)
        return value

    def _peek(self):
        return self.tokens[self.index] if self.index < len(self.tokens) else (None, None)

    def _take(self):
        token = self._peek()
        self.index += 1
        return token

    def _expect_op(self, symbol):
        kind, value = self._take()
        if kind != "op" or value != symbol:
            raise FormulaError("#VALUE!")

    def _comparison(self):
        left = self._concat()
        kind, value = self._peek()
        while kind == "op" and value in ("=", "<>", "<", "<=", ">", ">="):
            self._take()
            right = self._concat()
            if value == "=":
                left = left == right
            elif value == "<>":
                left = left != right
            elif value == "<":
                left = _as_number(left) < _as_number(right)
            elif value == "<=":
                left = _as_number(left) <= _as_number(right)
            elif value == ">":
                left = _as_number(left) > _as_number(right)
            else:
                left = _as_number(left) >= _as_number(right)
            kind, value = self._peek()
        return left

    def _concat(self):
        left = self._additive()
        kind, value = self._peek()
        while kind == "op" and value == "&":
            self._take()
            right = self._additive()
            left = f"{_text(left)}{_text(right)}"
            kind, value = self._peek()
        return left

    def _additive(self):
        left = self._term()
        kind, value = self._peek()
        while kind == "op" and value in ("+", "-"):
            self._take()
            right = self._term()
            if value == "+":
                left = _as_number(left) + _as_number(right)
            else:
                left = _as_number(left) - _as_number(right)
            kind, value = self._peek()
        return left

    def _term(self):
        left = self._power()
        kind, value = self._peek()
        while kind == "op" and value in ("*", "/"):
            self._take()
            right = self._power()
            if value == "*":
                left = _as_number(left) * _as_number(right)
            else:
                divisor = _as_number(right)
                if divisor == 0:
                    raise FormulaError("#DIV/0!")
                left = _as_number(left) / divisor
            kind, value = self._peek()
        return left

    def _power(self):
        left = self._unary()
        kind, value = self._peek()
        while kind == "op" and value == "^":
            self._take()
            right = self._unary()
            left = _as_number(left) ** _as_number(right)
            kind, value = self._peek()
        return left

    def _unary(self):
        kind, value = self._peek()
        if kind == "op" and value in ("-", "+"):
            self._take()
            operand = self._unary()
            return -_as_number(operand) if value == "-" else _as_number(operand)
        return self._postfix()

    def _postfix(self):
        value = self._primary()
        kind, op = self._peek()
        while kind == "op" and op == "%":
            self._take()
            value = _as_number(value) / 100.0
            kind, op = self._peek()
        return value

    def _primary(self):
        kind, value = self._take()
        if kind == "number":
            return value
        if kind == "string":
            return value
        if kind == "ref":
            sheet, coord = _split_sheet_ref(value, self.sheet_name)
            return self.cell_value(sheet, coord)
        if kind == "op" and value == "(":
            result = self._comparison()
            self._expect_op(")")
            return result
        if kind == "name":
            if value in ("TRUE", "FALSE"):
                return value == "TRUE"
            kind2, value2 = self._peek()
            if kind2 == "op" and value2 == "(":
                self._take()
                return self._call(value)
            raise FormulaError("#NAME?")
        raise FormulaError("#VALUE!")

    def _arguments(self):
        args = []
        kind, value = self._peek()
        if kind == "op" and value == ")":
            self._take()
            return args
        while True:
            kind, value = self._peek()
            if kind == "ref" and self._next_is_range():
                start_token = self._take()[1]
                self._take()
                end_kind, end_token = self._take()
                if end_kind != "ref":
                    raise FormulaError("#REF!")
                sheet, start = _split_sheet_ref(start_token, self.sheet_name)
                _end_sheet, end = _split_sheet_ref(end_token, sheet)
                args.append(self.range_values(sheet, start, end))
            else:
                args.append(self._comparison())
            kind, value = self._take()
            if kind == "op" and value == ")":
                return args
            if kind != "op" or value != ",":
                raise FormulaError("#VALUE!")

    def _next_is_range(self):
        following = self.index + 1
        if following >= len(self.tokens):
            return False
        kind, value = self.tokens[following]
        return kind == "op" and value == ":"

    def _call(self, name):
        if name in ("IF", "IFERROR") and self._has_lazy_form(name):
            return self._lazy_call(name)
        return _FUNCTIONS[name](self, self._arguments()) if name in _FUNCTIONS else self._raise_name()

    def _raise_name(self):
        raise FormulaError("#NAME?")

    def _has_lazy_form(self, name):
        return name in ("IF", "IFERROR")

    def _lazy_call(self, name):
        if name == "IFERROR":
            try:
                first = self._comparison()
            except FormulaError as exc:
                first = exc.code
        else:
            first = self._comparison()
        self._expect_op(",")
        if name == "IF":
            if _truthy(first):
                result = self._comparison()
                kind, value = self._peek()
                if kind == "op" and value == ")":
                    self._take()
                    return result
                self._expect_op(",")
                self._skip_argument()
                self._expect_op(")")
                return result
            self._skip_argument()
            kind, value = self._peek()
            if kind == "op" and value == ")":
                self._take()
                return False
            self._expect_op(",")
            result = self._comparison()
            self._expect_op(")")
            return result
        if first in _ERROR_CODES:
            fallback = self._comparison()
            self._expect_op(")")
            return fallback
        self._skip_argument()
        self._expect_op(")")
        return first

    def _skip_argument(self):
        depth = 0
        while True:
            kind, value = self._peek()
            if kind is None:
                raise FormulaError("#VALUE!")
            if kind == "op" and value == "(":
                depth += 1
            elif kind == "op" and value == ")":
                if depth == 0:
                    return
                depth -= 1
            elif kind == "op" and value == "," and depth == 0:
                return
            self.index += 1


def _text(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _truthy(value):
    if isinstance(value, str):
        return value.upper() == "TRUE"
    return bool(value)


def _numbers(args):
    return [_as_number(item) for item in _flatten(args) if item not in (None, "")]


def _fn_sum(_ev, args):
    return sum(_numbers(args))


def _fn_average(_ev, args):
    values = _numbers(args)
    if not values:
        raise FormulaError("#DIV/0!")
    return sum(values) / len(values)


def _fn_min(_ev, args):
    values = _numbers(args)
    return min(values) if values else 0


def _fn_max(_ev, args):
    values = _numbers(args)
    return max(values) if values else 0


def _fn_count(_ev, args):
    return sum(1 for item in _flatten(args) if isinstance(item, (int, float)))


def _fn_counta(_ev, args):
    return sum(1 for item in _flatten(args) if item not in (None, ""))


def _fn_round(_ev, args):
    value = _as_number(args[0])
    digits = int(_as_number(args[1])) if len(args) > 1 else 0
    return round(value, digits)


def _fn_abs(_ev, args):
    return abs(_as_number(args[0]))


def _fn_sqrt(_ev, args):
    value = _as_number(args[0])
    if value < 0:
        raise FormulaError("#NUM!")
    return value ** 0.5


def _fn_power(_ev, args):
    return _as_number(args[0]) ** _as_number(args[1])


def _fn_mod(_ev, args):
    divisor = _as_number(args[1])
    if divisor == 0:
        raise FormulaError("#DIV/0!")
    return _as_number(args[0]) % divisor


def _fn_int(_ev, args):
    return int(_as_number(args[0]))


def _fn_and(_ev, args):
    return all(_truthy(item) for item in _flatten(args))


def _fn_or(_ev, args):
    return any(_truthy(item) for item in _flatten(args))


def _fn_not(_ev, args):
    return not _truthy(args[0])


def _fn_concat(_ev, args):
    return "".join(_text(item) for item in _flatten(args))


def _fn_len(_ev, args):
    return len(_text(args[0]))


def _fn_left(_ev, args):
    return _text(args[0])[:int(_as_number(args[1]) if len(args) > 1 else 1)]


def _fn_right(_ev, args):
    count = int(_as_number(args[1]) if len(args) > 1 else 1)
    return _text(args[0])[-count:] if count else ""


def _fn_mid(_ev, args):
    start = int(_as_number(args[1])) - 1
    length = int(_as_number(args[2]))
    return _text(args[0])[max(0, start):max(0, start) + length]


def _fn_upper(_ev, args):
    return _text(args[0]).upper()


def _fn_lower(_ev, args):
    return _text(args[0]).lower()


def _fn_trim(_ev, args):
    return " ".join(_text(args[0]).split())


def _fn_vlookup(_ev, args):
    needle = args[0]
    table = args[1]
    column = int(_as_number(args[2]))
    exact = len(args) < 4 or not _truthy(args[3])
    if not isinstance(table, list) or not table:
        raise FormulaError("#N/A")
    for row in table:
        if not isinstance(row, list) or not row:
            continue
        candidate = row[0]
        matched = candidate == needle if exact else _text(candidate) <= _text(needle)
        if matched:
            if column < 1 or column > len(row):
                raise FormulaError("#REF!")
            return row[column - 1]
    raise FormulaError("#N/A")


_FUNCTIONS = {
    "SUM": _fn_sum, "AVERAGE": _fn_average, "MIN": _fn_min, "MAX": _fn_max,
    "COUNT": _fn_count, "COUNTA": _fn_counta, "ROUND": _fn_round,
    "ABS": _fn_abs, "SQRT": _fn_sqrt, "POWER": _fn_power, "MOD": _fn_mod,
    "INT": _fn_int, "AND": _fn_and, "OR": _fn_or, "NOT": _fn_not,
    "CONCAT": _fn_concat, "CONCATENATE": _fn_concat, "LEN": _fn_len,
    "LEFT": _fn_left, "RIGHT": _fn_right, "MID": _fn_mid,
    "UPPER": _fn_upper, "LOWER": _fn_lower, "TRIM": _fn_trim,
    "VLOOKUP": _fn_vlookup,
}


def info(path):
    source = _resolve(path, must_exist=True)
    workbook = load_workbook(str(source), data_only=False)
    sheets = []
    for sheet in workbook.worksheets:
        formulas = sum(
            1 for row in sheet.iter_rows()
            for cell in row
            if isinstance(cell.value, str) and cell.value.startswith("=")
        )
        sheets.append({
            "name": sheet.title,
            "dimensions": sheet.dimensions,
            "rows": sheet.max_row,
            "columns": sheet.max_column,
            "formulas": formulas,
        })
    return {"path": str(source), "sheets": sheets}


def read(path, sheet="", max_rows=200):
    source = _resolve(path, must_exist=True)
    workbook = load_workbook(str(source), data_only=False)
    names = [sheet] if sheet else workbook.sheetnames
    output = {}
    for name in names:
        if name not in workbook.sheetnames:
            raise ValueError(f"Unknown sheet: {name}")
        worksheet = workbook[name]
        rows = []
        for row in worksheet.iter_rows(max_row=min(worksheet.max_row, int(max_rows))):
            rows.append([cell.value for cell in row])
        output[name] = rows
    return {"path": str(source), "sheets": output}


def create(path="", sheets=None, out=""):
    if not isinstance(sheets, list) or not sheets:
        raise ValueError("sheets must be a non-empty list")
    workbook = Workbook()
    workbook.remove(workbook.active)
    for spec in sheets:
        name = str(spec.get("name") or f"Sheet{len(workbook.sheetnames) + 1}")[:31]
        worksheet = workbook.create_sheet(name)
        rows = spec.get("rows") or []
        for r_index, row in enumerate(rows, start=1):
            if not isinstance(row, list):
                raise ValueError("each row must be a list")
            for c_index, value in enumerate(row, start=1):
                cell = worksheet.cell(row=r_index, column=c_index, value=value)
                if isinstance(value, str) and value.startswith("="):
                    cell.font = Font(color="000000")
                else:
                    cell.font = Font(color="0000FF")
        for column in range(1, (max((len(row) for row in rows), default=0)) + 1):
            worksheet.column_dimensions[get_column_letter(column)].width = 18
        worksheet.freeze_panes = "A2"
    target = _resolve(out or path, default_name="workbook.xlsx")
    workbook.save(str(target))
    return {"out": str(target), "sheets": workbook.sheetnames}


def recalc(path, out="", max_cells=20000):
    source = _resolve(path, must_exist=True)
    workbook = load_workbook(str(source), data_only=False)
    evaluator = _Evaluator(workbook)
    values = {}
    errors = {}
    visited = 0
    for worksheet in workbook.worksheets:
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value is None:
                    continue
                visited += 1
                if visited > max_cells:
                    raise ValueError("Workbook too large to recalculate offline")
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    try:
                        result = evaluator.cell_value(worksheet.title, cell.coordinate)
                    except FormulaError as exc:
                        result = exc.code
                    except ZeroDivisionError:
                        result = "#DIV/0!"
                    except Exception:
                        result = "#VALUE!"
                    values[f"{worksheet.title}!{cell.coordinate}"] = result
                    if isinstance(result, str) and result in _ERROR_CODES:
                        errors[f"{worksheet.title}!{cell.coordinate}"] = {
                            "formula": cell.value,
                            "error": result,
                        }
    if out:
        target = _resolve(out, default_name=f"{source.stem}_values.xlsx")
        clone = load_workbook(str(source), data_only=False)
        for key, result in values.items():
            sheet_name, coord = key.rsplit("!", 1)
            if sheet_name in clone.sheetnames:
                clone[sheet_name][coord] = result
        clone.save(str(target))
        values_path = str(target)
    else:
        values_path = ""
    return {
        "path": str(source),
        "formulas": len(values),
        "errors": errors,
        "values": values,
        "values_path": values_path,
    }


def validate(path):
    report = recalc(path)
    return {
        "path": report["path"],
        "formulas": report["formulas"],
        "error_count": len(report["errors"]),
        "errors": report["errors"],
        "ok": not report["errors"],
    }


def apply_model_style(path, input_cells=None, assumption_cells=None,
                      external_cells=None, out=""):
    source = _resolve(path, must_exist=True)
    workbook = load_workbook(str(source), data_only=False)
    worksheet = workbook.worksheets[0]
    for coord in input_cells or []:
        worksheet[str(coord)].font = _INPUT_FONT
    for coord in external_cells or []:
        worksheet[str(coord)].font = _EXTERNAL_FONT
    for coord in assumption_cells or []:
        worksheet[str(coord)].fill = _ASSUMPTION_FILL
    for row in worksheet.iter_rows():
        for cell in row:
            if isinstance(cell.value, str) and cell.value.startswith("="):
                cell.font = Font(color="000000")
    target = _resolve(out or f"{source.stem}_styled.xlsx")
    workbook.save(str(target))
    return {"out": str(target)}
