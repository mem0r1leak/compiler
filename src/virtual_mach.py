import operator
from email.policy import default

from codegen import Instruction

BINARY_OPS = {
    "ADD": operator.add,
    "SUB": operator.sub,
    "MUL": operator.mul,
    "DIV": operator.truediv,
}


def read_code(fname: str) -> list[Instruction]:
    with open(fname, "r") as f:
        return [Instruction(*line.split()) for line in f if line.strip()]


class Executor:
    def __init__(self, instructions: list[Instruction]):
        self.instructions = instructions
        self.variables: dict[str, float] = {}
        self.ip = 0

    def execute(self) -> None:
        while self.ip < len(self.instructions):
            self.ip = self.step()

    def get_value(self, operand: str) -> float:
        a = operand.split('#')
        if len(a) == 2:
            b = f'{a[0]}#{int(self.get_value(a[1]))}'
            if b in self.variables:
                return self.variables[b]
            else:
                raise Exception(f"Variable: {a[0]}#{a[1]} does not exist")
        if operand.startswith("__") and operand.endswith("__"):
            return operand.lstrip("__").rstrip("__")
        try:
            return float(a[0])
        except:
            if a[0] in self.variables:
                return self.variables[operand]
            else:
                raise ValueError(f"Using undefined variable: {operand}")


    def step(self) -> int:
        inst = self.instructions[self.ip]
        opcode = inst.opcode.upper()
        args = inst.args

        if opcode in BINARY_OPS:
            self.variables[args[2]] = BINARY_OPS[opcode](
                self.get_value(args[0]), self.get_value(args[1])
            )
        elif opcode == "COPY":
            self.variables[args[1]] = self.get_value(args[0])
        elif opcode == "GOTO":
            return int(args[0])
        elif opcode == "GOTOIF":
            if self.get_value(args[0]) > 0:
                return int(args[1])
        elif opcode == "GOTOIFNOT":
            if self.get_value(args[0]) <= 0:
                return int(args[1])
        elif opcode == "READ":
            self.variables[args[0]] = float(input())
        elif opcode == "WRITE":
            print(self.get_value(args[0]))
        else:
            raise ValueError(f"Unknown instruction: {inst}")

        return self.ip + 1


if __name__ == "__main__":
    insts = read_code("out.ff")
    Executor(insts).execute()
