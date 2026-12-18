/* expect-error: passing a struct or union containing long double members by value is not supported */
/* Not implemented: records with long double members (class X87). */
struct LD { long double x; };
int f(struct LD v) { return v.x != 0; }
int main(void) { return 0; }
