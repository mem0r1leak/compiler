from codegen import Codegen, Instruction
from optimizations import optimize
from parser import Parser
from tokenizer import tokenize

example = """
read> a;
read> b;
read> c;
d=c*a;
if [d*2-3.5] {
    while [b-5] {
        a = a + 2 * c;
        b = b - 1;
    }
}
write> a;
"""

example2 = """
a = 1;
b = 1;
c = -5;

if [4*a*c-b*b] {
    write> __коренів_нема__;
}
ifnot [4*a*c-b*b] {
    ifnot [b*b-4*a*c] {
        x0 = -b / (a*2);
        write> x0;
    }
}
if [b*b-4*a*c] {
    xn = 1 - b / (2*a);
    j=13;
    while [j] {
        num = a*xn*xn+b*xn+c;
        xn = xn - (a*xn*xn+b*xn+c)/(2*a*xn+b);
        j=j-1;
    }
    write> xn;
    x2= -b/a-xn;
    write> x2;
}
"""

ex2 = """
a#1 = 5;
a#2 = 6;
write> a#1;
i = 2;
write> a#i;
"""


def compile_source(source: str) -> list[Instruction]:
    tokens = tokenize(source)
    ast = Parser(tokens).parse()
    ast = optimize(ast)
    return Codegen(ast).translate()


def main() -> None:
    instructions = compile_source(ex2)
    with open("out.ff", "w") as f:
        for inst in instructions:
            f.write(f"{inst}\n")

    import virtual_mach
    insts = virtual_mach.read_code("out.ff")
    virtual_mach.Executor(insts).execute()


if __name__ == "__main__":
    main()
