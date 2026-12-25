// lets a program that asks for Xlib surfaces use a SwiftShader that only has xcb ones (scratch, for looking at pictures only)
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
typedef void (*Fn)(void);
typedef struct { char name[256]; uint32_t version; } Ext;
typedef struct { uint32_t sType; const void *pNext; uint32_t flags; const void *app; uint32_t layers; const char *const *layer; uint32_t count; const char *const *ext; } Inst;
typedef struct { uint32_t sType; const void *pNext; uint32_t flags; void *dpy; unsigned long window; } Xlib;
typedef struct { uint32_t sType; const void *pNext; uint32_t flags; void *conn; uint32_t window; } Xcb;
static void *lib; static Fn (*gipa)(void *, const char *); static int32_t (*neg)(uint32_t *); static Fn (*gpdpa)(void *, const char *); static void *(*xget)(void *);
__attribute__((constructor)) static void start(void) { lib = dlopen(getenv("SWIFT"), RTLD_NOW | RTLD_LOCAL); gipa = (void *)dlsym(lib, "vk_icdGetInstanceProcAddr"); neg = (void *)dlsym(lib, "vk_icdNegotiateLoaderICDInterfaceVersion"); gpdpa = (void *)dlsym(lib, "vk_icdGetPhysicalDeviceProcAddr"); void *x = dlopen("libX11-xcb.so.1", RTLD_NOW); if (x) xget = (void *)dlsym(x, "XGetXCBConnection"); }
int32_t vk_icdNegotiateLoaderICDInterfaceVersion(uint32_t *v) { return neg(v); }
static int32_t enumerate(const char *layer, uint32_t *n, Ext *out) {
  int32_t (*real)(const char *, uint32_t *, Ext *) = (void *)gipa(0, "vkEnumerateInstanceExtensionProperties"); uint32_t have = 0; real(layer, &have, 0);
  if (!out) { *n = have + 1; return 0; } uint32_t room = *n, got = room < have ? room : have; real(layer, &got, out); if (room > got) { memset(&out[got], 0, sizeof(Ext)); strcpy(out[got].name, "VK_KHR_xlib_surface"); out[got].version = 6; got++; } *n = got; return got < have + 1 ? 5 : 0; }
static int32_t create(const Inst *info, const void *alloc, void **out) {
  Inst c = *info; const char **e = malloc(sizeof(char *) * (c.count + 1)); for (uint32_t k = 0; k < c.count; k++) e[k] = strcmp(c.ext[k], "VK_KHR_xlib_surface") ? c.ext[k] : "VK_KHR_xcb_surface"; c.ext = e;
  int32_t (*real)(const Inst *, const void *, void **) = (void *)gipa(0, "vkCreateInstance"); int32_t r = real(&c, alloc, out); free(e); return r; }
static int32_t surface(void *instance, const Xlib *info, const void *alloc, void *out) {
  Xcb c = {1000005000, 0, 0, xget(info->dpy), (uint32_t)info->window}; int32_t (*real)(void *, const Xcb *, const void *, void *) = (void *)gipa(instance, "vkCreateXcbSurfaceKHR"); return real(instance, &c, alloc, out); }
static uint32_t present(void *pd, uint32_t q, void *dpy, unsigned long v) { return 1; }
static Fn mine(const char *n) { if (!strcmp(n, "vkEnumerateInstanceExtensionProperties")) return (Fn)enumerate; if (!strcmp(n, "vkCreateInstance")) return (Fn)create; if (!strcmp(n, "vkCreateXlibSurfaceKHR")) return (Fn)surface; if (!strcmp(n, "vkGetPhysicalDeviceXlibPresentationSupportKHR")) return (Fn)present; return 0; }
Fn vk_icdGetInstanceProcAddr(void *i, const char *n) { Fn f = mine(n); return f ? f : gipa(i, n); }
Fn vk_icdGetPhysicalDeviceProcAddr(void *i, const char *n) { if (!strcmp(n, "vkGetPhysicalDeviceXlibPresentationSupportKHR")) return (Fn)present; return gpdpa ? gpdpa(i, n) : 0; }
