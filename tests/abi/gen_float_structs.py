#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Generate the float-struct interop pairs in tests/abi.

Writes float_struct_{callee,caller}_{xcc,gcc}.c.  The callee file defines
ret_X / take_* functions for every record type below; the caller file fills
records, calls them and checks every member.  xcc-callee pairs with
gcc-caller and the reverse, so both sides of each classification are checked
against gcc.  Rerun after editing TYPES: python3 tests/abi/gen_float_structs.py
"""
import os

# name -> (declaration, [(access, ctype or 'bit5')], union_member_only)
TYPES = {
    "F1":  ("struct F1 { float a; }", [("a", "float")]),
    "F2":  ("struct F2 { float a, b; }", [("a", "float"), ("b", "float")]),
    "F3":  ("struct F3 { float a, b, c; }",
            [("a", "float"), ("b", "float"), ("c", "float")]),
    "F4":  ("struct F4 { float a, b, c, d; }",
            [(m, "float") for m in "abcd"]),
    "FA5": ("struct FA5 { float v[5]; }", [("v[%d]" % i, "float") for i in range(5)]),
    "D1":  ("struct D1 { double a; }", [("a", "double")]),
    "DD":  ("struct DD { double a, b; }", [("a", "double"), ("b", "double")]),
    "DF":  ("struct DF { double a; float b; }", [("a", "double"), ("b", "float")]),
    "FFD": ("struct FFD { float a, b; double c; }",
            [("a", "float"), ("b", "float"), ("c", "double")]),
    "IF":  ("struct IF { int a; float b; }", [("a", "int"), ("b", "float")]),
    "IIF": ("struct IIF { int a, b; float c; }",
            [("a", "int"), ("b", "int"), ("c", "float")]),
    "CF":  ("struct CF { char a[3]; float b; }",
            [("a[0]", "char"), ("a[1]", "char"), ("a[2]", "char"), ("b", "float")]),
    "LD":  ("struct LD { long a; double b; }", [("a", "long"), ("b", "double")]),
    "DL":  ("struct DL { double a; long b; }", [("a", "double"), ("b", "long")]),
    "FFL": ("struct FFL { float a, b; long c; }",
            [("a", "float"), ("b", "float"), ("c", "long")]),
    "UIF": ("union UIF { int a; float b; }", [("a", "int")]),
    "UDL": ("union UDL { double a; long b; }", [("b", "long")]),
    "UFD": ("union UFD { float a; double b; }", [("b", "double")]),
    "NEST": ("struct NEST { struct { float x, y; } p; struct { float z; int w; } q; }",
             [("p.x", "float"), ("p.y", "float"), ("q.z", "float"), ("q.w", "int")]),
    "BF":  ("struct BF { float a; int b : 5; }", [("a", "float"), ("b", "bit5")]),
    "DA2": ("struct DA2 { double v[2]; }", [("v[0]", "double"), ("v[1]", "double")]),
}

def tag(name):
    return ("union " if name.startswith("U") and name != "UNKNOWN" and
            TYPES[name][0].startswith("union") else "struct ") + name

def val(ct, j):
    if ct == "bit5":
        return "((n + %d) & 15)" % j
    if ct in ("float", "double"):
        return "(%s)((n * 7 + %d) * 0.5)" % (ct, j + 1)
    return "(%s)(n * 7 + %d)" % (ct, j + 1)

def helpers(name):
    decl, members = TYPES[name]
    t = tag(name)
    fill = ["static %s fill_%s(int n)\n{\n    %s s;\n    memset(&s, 0, sizeof s);" % (t, name, t)]
    chk = ["static int check_%s(%s s, int n)\n{\n    int bad = 0;" % (name, t)]
    for j, (acc, ct) in enumerate(members):
        fill.append("    s.%s = %s;" % (acc, val(ct, j)))
        chk.append("    bad += s.%s != %s;" % (acc, val(ct, j)))
    fill.append("    return s;\n}")
    chk.append("    return bad;\n}")
    return "\n".join(fill) + "\n\n" + "\n".join(chk) + "\n"

def protos(name):
    t = tag(name)
    return ("%s ret_%s(int n);\n"
            "int take_%s(%s s, int n);\n"
            "int take_gpr5_%s(long a1, long a2, long a3, long a4, long a5, %s s, long t, int n);\n"
            "int take_xmm7_%s(double d1, double d2, double d3, double d4, double d5, double d6, double d7, %s s, double t, int n);\n"
            "int take_mix_%s(%s s, int i, %s u, double d, int n);\n"
            % (t, name, name, t, name, t, name, t, name, t, t))

def callee(name):
    t = tag(name)
    return (
"%s ret_%s(int n) { return fill_%s(n); }\n"
"int take_%s(%s s, int n) { return check_%s(s, n); }\n"
"int take_gpr5_%s(long a1, long a2, long a3, long a4, long a5, %s s, long t, int n)\n"
"{\n    return (a1 != 1) + (a2 != 2) + (a3 != 3) + (a4 != 4) + (a5 != 5) +\n"
"           (t != 99) + check_%s(s, n);\n}\n"
"int take_xmm7_%s(double d1, double d2, double d3, double d4, double d5, double d6, double d7, %s s, double t, int n)\n"
"{\n    return (d1 != 1.5) + (d2 != 2.5) + (d3 != 3.5) + (d4 != 4.5) + (d5 != 5.5) +\n"
"           (d6 != 6.5) + (d7 != 7.5) + (t != 99.5) + check_%s(s, n);\n}\n"
"int take_mix_%s(%s s, int i, %s u, double d, int n)\n"
"{\n    return check_%s(s, n) + (i != 42) + check_%s(u, n + 1) + (d != 3.25);\n}\n"
% (t, name, name, name, t, name, name, t, name, name, t, name, name, t, t, name, name))

def caller(name):
    t = tag(name)
    return (
"    { %s v = ret_%s(3); bad += check_%s(v, 3); }\n"
"    bad += take_%s(fill_%s(4), 4);\n"
"    bad += take_gpr5_%s(1, 2, 3, 4, 5, fill_%s(5), 99, 5);\n"
"    bad += take_xmm7_%s(1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, fill_%s(6), 99.5, 6);\n"
"    bad += take_mix_%s(fill_%s(7), 42, fill_%s(8), 3.25, 7);\n"
% (t, name, name, name, name, name, name, name, name, name, name, name))

def build(role, who):
    names = list(TYPES)
    out = ["/* SPDX-License-Identifier: MIT */"]
    if who == "xcc":
        peer = "float_struct_%s_gcc.c" % ("caller" if role == "callee" else "callee")
        out += ["/* expect: 0 */", "/* abi-role: %s */" % role, "/* abi-peer: %s */" % peer]
    out.append("/* Generated by tests/abi/gen_float_structs.py; do not edit by hand. */")
    out.append("#include <string.h>")
    out += [TYPES[n][0] + ";" for n in names]
    out.append("")
    for n in names:
        out.append(helpers(n))
    if role == "callee":
        out += [callee(n) for n in names]
    else:
        out += [protos(n) for n in names]
        out.append("int main(void)\n{\n    int bad = 0;")
        out += [caller(n) for n in names]
        out.append("    return bad != 0;\n}")
    return "\n".join(out) + "\n"

here = os.path.dirname(os.path.abspath(__file__))
for role in ("callee", "caller"):
    for who in ("xcc", "gcc"):
        with open(os.path.join(here, "float_struct_%s_%s.c" % (role, who)), "w") as f:
            f.write(build(role, who))
