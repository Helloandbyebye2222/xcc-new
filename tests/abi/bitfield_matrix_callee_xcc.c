/* SPDX-License-Identifier: MIT */
/* expect: 0 */
/* abi-role: callee */
/* abi-peer: bitfield_matrix_caller_gcc.c */
/* SysV bit-field layout: xcc callee, gcc caller. */
struct A { int b:3; short s; };
struct B { char c; int x:4; char d; };
struct C { int a:20; int b:20; };
struct D { char c[5]; int b:3; char e; };
struct E { int a:5; long l; int z:7; };
struct A ra(void) { struct A s; s.b = 2; s.s = 300; return s; }
struct B rb(void) { struct B s; s.c = 7; s.x = 5; s.d = 9; return s; }
struct C rc(void) { struct C s; s.a = 1000; s.b = -500; return s; }
struct D rd(void) { struct D s; int i; for (i = 0; i < 5; i++) s.c[i] = i + 1; s.b = 3; s.e = 11; return s; }
struct E re(void) { struct E s; s.a = 7; s.l = 123456789012L; s.z = -20; return s; }
int args(struct A a, struct B b, struct C c, struct D d, struct E e)
{
    int bad = 0, i;
    bad += (a.b != 2) + (a.s != 300);
    bad += (b.c != 7) + (b.x != 5) + (b.d != 9);
    bad += (c.a != 1000) + (c.b != -500);
    for (i = 0; i < 5; i++) bad += (d.c[i] != i + 1);
    bad += (d.b != 3) + (d.e != 11);
    bad += (e.a != 7) + (e.l != 123456789012L) + (e.z != -20);
    return bad;
}
