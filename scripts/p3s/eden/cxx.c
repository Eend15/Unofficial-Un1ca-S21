/* std::__1::__libcpp_verbose_abort(char const*, ...): the newer EDEN libraries call it, the VNDK 30 libc++ of this vendor does not have it. */
#include <stdarg.h>
extern int __android_log_vprint(int, const char *, const char *, va_list);
extern void abort(void) __attribute__((noreturn));
__attribute__((visibility("default"), noreturn)) void _ZNSt3__122__libcpp_verbose_abortEPKcz(const char *f, ...) {
    va_list a;
    va_start(a, f);
    __android_log_vprint(7, "libc++", f, a);
    va_end(a);
    abort();
}
