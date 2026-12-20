/* SPDX-License-Identifier: MIT */
/* expect: 0 */
/* SysV layout: bit-fields pack by bit position; sizes/offsets match gcc. */
struct A { int b : 3; short s; };
struct B { char c; int x : 4; char d; };
struct C { int a : 20; int b : 20; };
struct D { char c[5]; int b : 3; char e; };
struct E { int a : 5; long l; int z : 7; };
struct F { char c; int : 0; char d; };
struct G { int a : 3; int : 4; int b : 3; short s; };
struct H { int a : 32; char c; };
union U { int a : 3; char c[5]; };
union V { char c; int : 20; };
struct I { unsigned a : 31; unsigned b : 2; char c; };
#define OFF(t, m) ((int)(long)&((t *)0)->m)

int main(void)
{
    int bad = 0;
    bad += sizeof(struct A) != 4 || OFF(struct A, s) != 2;
    bad += sizeof(struct B) != 4 || OFF(struct B, d) != 2;
    bad += sizeof(struct C) != 8;
    bad += sizeof(struct D) != 8 || OFF(struct D, e) != 6;
    bad += sizeof(struct E) != 24 || OFF(struct E, l) != 8;
    bad += sizeof(struct F) != 5 || OFF(struct F, d) != 4;
    bad += sizeof(struct G) != 4 || OFF(struct G, s) != 2;
    bad += sizeof(struct H) != 8 || OFF(struct H, c) != 4;
    bad += sizeof(union U) != 8;
    bad += sizeof(struct I) != 8 || OFF(struct I, c) != 5;
    bad += sizeof(union V) != 3;
    return bad;
}
