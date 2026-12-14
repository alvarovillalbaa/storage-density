"""Bounded data interpreter for a narrow NumPy object-array wire format.

No pickle loader, NumPy import, arbitrary constructor or source code executes.
Unsupported opcodes/globals refuse. Thermal channel successor; the electrical decoder remains immutable.
"""
import ast
import math
import pickletools
import struct

MAX_BYTES = 16 * 1024 * 1024
MAX_ROWS = 250000
MAX_OPS = 5000000
MAX_MEMO = 2000000
SYMBOLS = {
    'numpy ndarray', 'numpy dtype',
    'numpy.core.multiarray _reconstruct', 'numpy._core.multiarray _reconstruct',
    'numpy.core.multiarray scalar', 'numpy._core.multiarray scalar',
}
MARK = object()


class Refused(ValueError):
    pass


class Symbol:
    def __init__(self, name):
        self.name = name


class DType:
    def __init__(self, code):
        if code not in ('O8', 'O4', 'f8', 'f4', 'i8', 'i4'):
            raise Refused('unsupported dtype')
        self.code, self.order = code, None

    def build(self, state):
        if (type(state) is not tuple or len(state) != 8 or state[0] != 3
                or state[1] not in ('|', '<', '>') or state[2:5] != (None, None, None)
                or state[5:7] != (-1, -1)
                or type(state[7]) is not int or state[7] not in (0, 63)):
            raise Refused('unsupported dtype state')
        if self.order is not None:
            raise Refused('dtype rebuilt')
        self.order = state[1]


class Array:
    def __init__(self):
        self.rows = None

    def build(self, state):
        if (self.rows is not None or type(state) is not tuple or len(state) != 5
                or state[0] != 1 or type(state[1]) is not tuple or len(state[1]) != 1
                or type(state[1][0]) is not int or not 1 <= state[1][0] <= MAX_ROWS
                or type(state[2]) is not DType or state[2].code not in ('O4', 'O8')
                or state[2].order != '|' or state[3] is not False
                or type(state[4]) is not list or len(state[4]) != state[1][0]):
            raise Refused('unsupported object array state')
        self.rows = state[4]


def reduce_data(symbol, args):
    if type(symbol) is not Symbol or type(args) is not tuple:
        raise Refused('unsupported reduce target')
    name = symbol.name
    if name.endswith(' _reconstruct'):
        if (len(args) != 3 or type(args[0]) is not Symbol
                or args[0].name != 'numpy ndarray' or args[1:] != ((0,), b'b')):
            raise Refused('unsupported array reconstruction')
        return Array()
    if name == 'numpy dtype':
        if len(args) != 3 or type(args[0]) is not str or args[1:] != (False, True):
            raise Refused('unsupported dtype construction')
        return DType(args[0])
    if name.endswith(' scalar'):
        if len(args) != 2 or type(args[0]) is not DType or type(args[1]) is not bytes:
            raise Refused('unsupported scalar')
        dtype, raw = args
        if dtype.order not in ('<', '>') or dtype.code not in ('f8', 'f4', 'i8', 'i4'):
            raise Refused('unsupported numeric scalar')
        fmt = {'f8': 'd', 'f4': 'f', 'i8': 'q', 'i4': 'i'}[dtype.code]
        if len(raw) != struct.calcsize(fmt):
            raise Refused('numeric scalar size differs')
        return struct.unpack(dtype.order + fmt, raw)[0]
    raise Refused('unsupported reduce symbol')


def interpret(stream):
    if len(stream) > MAX_BYTES or stream[:2] != b'\x80\x03':
        raise Refused('protocol or byte budget')
    stack, memo, marks = [], {}, 0

    def pop():
        if not stack or stack[-1] is MARK:
            raise Refused('stack underflow')
        return stack.pop()

    def group():
        nonlocal marks
        if not marks:
            raise Refused('missing mark')
        at = len(stack) - 1
        while stack[at] is not MARK:
            at -= 1
        values = stack[at + 1:]
        del stack[at:]
        marks -= 1
        return values

    def put_items(target, items):
        if type(target) is not dict or len(items) % 2:
            raise Refused('invalid dictionary')
        for key, value in zip(items[::2], items[1::2]):
            if type(key) is not str or key in target or key not in ('time', 'sensor_top', 'sensor_bottom'):
                raise Refused('duplicate or unknown channel')
            target[key] = value

    try:
        for count, (op, arg, pos) in enumerate(pickletools.genops(stream), 1):
            if count > MAX_OPS or len(stack) > MAX_ROWS * 8:
                raise Refused('operation or stack budget')
            name = op.name
            if name == 'PROTO':
                if pos != 0 or arg != 3:
                    raise Refused('only protocol 3 admitted')
            elif name in ('BININT', 'BININT1', 'BININT2', 'LONG1', 'LONG4', 'BINFLOAT',
                          'BINUNICODE', 'SHORT_BINBYTES', 'BINBYTES'):
                if type(arg) is int and arg.bit_length() > 64:
                    raise Refused('integer budget')
                stack.append(arg)
            elif name in ('NONE', 'NEWFALSE', 'NEWTRUE'):
                stack.append({'NONE': None, 'NEWFALSE': False, 'NEWTRUE': True}[name])
            elif name == 'GLOBAL':
                if arg not in SYMBOLS:
                    raise Refused('unsupported global: ' + arg)
                stack.append(Symbol(arg))
            elif name in ('BINPUT', 'LONG_BINPUT'):
                if type(arg) is not int or not 0 <= arg < MAX_MEMO or arg in memo or not stack:
                    raise Refused('memo budget or duplicate')
                memo[arg] = stack[-1]
            elif name in ('BINGET', 'LONG_BINGET'):
                if arg not in memo:
                    raise Refused('missing memo')
                stack.append(memo[arg])
            elif name == 'MARK':
                marks += 1
                if marks > 64:
                    raise Refused('nesting budget')
                stack.append(MARK)
            elif name in ('EMPTY_TUPLE', 'EMPTY_LIST', 'EMPTY_DICT'):
                stack.append({'EMPTY_TUPLE': tuple, 'EMPTY_LIST': list, 'EMPTY_DICT': dict}[name]())
            elif name == 'TUPLE':
                stack.append(tuple(group()))
            elif name in ('TUPLE1', 'TUPLE2', 'TUPLE3'):
                values = [pop() for _ in range(int(name[-1]))]
                stack.append(tuple(reversed(values)))
            elif name in ('APPEND', 'APPENDS'):
                values = [pop()] if name == 'APPEND' else group()
                if not stack or type(stack[-1]) is not list or len(stack[-1]) + len(values) > MAX_ROWS:
                    raise Refused('list budget or target')
                stack[-1].extend(values)
            elif name in ('SETITEM', 'SETITEMS'):
                if name == 'SETITEM':
                    value, key = pop(), pop()
                    values = [key, value]
                else:
                    values = group()
                if not stack:
                    raise Refused('missing dictionary')
                put_items(stack[-1], values)
            elif name == 'REDUCE':
                args, symbol = pop(), pop()
                stack.append(reduce_data(symbol, args))
            elif name == 'BUILD':
                state = pop()
                if not stack or type(stack[-1]) not in (Array, DType):
                    raise Refused('unsupported build target')
                stack[-1].build(state)
            elif name == 'STOP':
                if pos != len(stream) - 1 or marks or len(stack) != 1 or type(stack[0]) is not Array:
                    raise Refused('trailing bytes or incomplete array')
                if stack[0].rows is None:
                    raise Refused('unbuilt array')
                return stack[0].rows
            else:
                raise Refused('unsupported opcode: ' + name)
    except (ValueError, IndexError, TypeError, OverflowError, UnicodeError) as exc:
        raise Refused(str(exc)) from exc
    raise Refused('no terminal array')


def header(raw, complete=True):
    if len(raw) > MAX_BYTES or raw[:8] != b'\x93NUMPY\x01\x00' or len(raw) < 10:
        raise Refused('unsupported NPY magic or size')
    length = int.from_bytes(raw[8:10], 'little')
    if not 1 <= length <= 4096 or len(raw) < 10 + length:
        raise Refused('incomplete or oversized NPY header')
    try:
        obj = ast.literal_eval(raw[10:10 + length].decode('ascii').strip())
    except (ValueError, SyntaxError, UnicodeError) as exc:
        raise Refused('invalid NPY literal') from exc
    if (type(obj) is not dict or set(obj) != {'descr', 'fortran_order', 'shape'}
            or obj['descr'] != '|O' or obj['fortran_order'] is not False
            or type(obj['shape']) is not tuple or len(obj['shape']) != 1
            or type(obj['shape'][0]) is not int or not 1 <= obj['shape'][0] <= MAX_ROWS):
        raise Refused('unsupported NPY schema')
    if complete and len(raw) == 10 + length:
        raise Refused('missing object data')
    return obj, 10 + length


def decode(raw):
    obj, at = header(raw)
    rows = interpret(raw[at:])
    if len(rows) != obj['shape'][0]:
        raise Refused('header and array shape differ')
    result = []
    for row in rows:
        if type(row) is not dict or set(row) != {'time', 'sensor_top', 'sensor_bottom'}:
            raise Refused('missing or extra channel')
        values = tuple(row[k] for k in ('time', 'sensor_top', 'sensor_bottom'))
        if any(type(x) not in (int, float) or not math.isfinite(x) for x in values):
            raise Refused('nonfinite or nonnumeric channel')
        result.append(tuple(float(x) for x in values))
    return result
