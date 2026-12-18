/* expect-error: returning a struct or union containing long double members is not supported */
/* Not implemented: records with long double members (class X87). */
struct LD { long double x; };
struct LD f(void) { struct LD v; v.x = 1; return v; }
int main(void) { return 0; }
