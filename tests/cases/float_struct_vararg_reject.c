/* expect-error: passing a struct or union containing floating members through '...' is not supported */
/* Not implemented: float/double records in the variable part of a call. */
struct P { float x, y; };
int f(int n, ...);
int main(void) { struct P p; p.x = 1; p.y = 2; return f(1, 2, p); }
