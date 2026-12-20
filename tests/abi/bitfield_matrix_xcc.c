/* SPDX-License-Identifier: MIT */
/* expect: 0 */
/* abi-role: caller */
/* abi-peer: bitfield_matrix_gcc.c */
/* SysV bit-field layout: xcc caller, gcc callee. */
struct A { int b:3; short s; };
struct B { char c; int x:4; char d; };
struct C { int a:20; int b:20; };
struct D { char c[5]; int b:3; char e; };
struct E { int a:5; long l; int z:7; };
struct A ra(void); struct B rb(void); struct C rc(void); struct D rd(void); struct E re(void);
int args(struct A a, struct B b, struct C c, struct D d, struct E e);
int main(void)
{
    struct A a; struct B b; struct C c; struct D d; struct E e; int bad = 0, i;
    if (sizeof(struct A) != 4 || sizeof(struct B) != 4 || sizeof(struct C) != 8 ||
        sizeof(struct D) != 8 || sizeof(struct E) != 24) return 100;
    a = ra(); b = rb(); c = rc(); d = rd(); e = re();
    bad += (a.b != 2) + (a.s != 300);
    bad += (b.c != 7) + (b.x != 5) + (b.d != 9);
    bad += (c.a != 1000) + (c.b != -500);
    for (i = 0; i < 5; i++) bad += (d.c[i] != i + 1);
    bad += (d.b != 3) + (d.e != 11);
    bad += (e.a != 7) + (e.l != 123456789012L) + (e.z != -20);
    if (bad) return bad;
    return args(a, b, c, d, e);
}
