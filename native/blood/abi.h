/* Compile-time checks only. These declarations are never linked. */
#include <stddef.h>
#include <SDL3/SDL.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include <hb.h>
#include <png.h>
#define CHECK(e) _Static_assert((e), #e)
#define OFFSET(t, field, n) CHECK(offsetof(t, field) == n)
CHECK(sizeof(wchar_t) == 4);
CHECK(sizeof(void *) == 8 && sizeof(long) == 8);
CHECK(sizeof(FT_Vector) == 16);
OFFSET(FT_Vector, y, 8);
CHECK(SDL_BYTEORDER == SDL_LIL_ENDIAN);
CHECK(sizeof(SDL_Rect) == 16);
OFFSET(SDL_Rect, x, 0);
OFFSET(SDL_Rect, y, 4);
OFFSET(SDL_Rect, w, 8);
OFFSET(SDL_Rect, h, 12);
CHECK(sizeof(SDL_Event) == 128);
OFFSET(SDL_CommonEvent, timestamp, 8);
OFFSET(SDL_KeyboardEvent, timestamp, 8);
OFFSET(SDL_TextEditingEvent, timestamp, 8);
OFFSET(SDL_TextInputEvent, timestamp, 8);
OFFSET(SDL_MouseButtonEvent, timestamp, 8);
CHECK(_Generic(&SDL_GetCurrentVideoDriver, const char *(SDLCALL *)(void): 1, default: 0));
CHECK(_Generic(&SDL_GetTicksNS, Uint64 (SDLCALL *)(void): 1, default: 0));
OFFSET(SDL_KeyboardEvent, key, 28);
OFFSET(SDL_KeyboardEvent, mod, 32);
OFFSET(SDL_KeyboardEvent, repeat, 37);
OFFSET(SDL_TextInputEvent, text, 24);
CHECK(SDL_EVENT_DROP_FILE == 0x1000);
OFFSET(SDL_DropEvent, data, 40);
OFFSET(SDL_MouseMotionEvent, state, 24);
OFFSET(SDL_MouseMotionEvent, x, 28);
OFFSET(SDL_MouseMotionEvent, y, 32);
OFFSET(SDL_MouseButtonEvent, windowID, 16);
OFFSET(SDL_MouseButtonEvent, which, 20);
OFFSET(SDL_MouseButtonEvent, clicks, 26);
OFFSET(SDL_MouseButtonEvent, x, 28);
OFFSET(SDL_MouseButtonEvent, y, 32);
OFFSET(SDL_MouseWheelEvent, y, 28);
OFFSET(SDL_MouseWheelEvent, direction, 32);
OFFSET(SDL_MouseWheelEvent, mouse_x, 36);
OFFSET(SDL_MouseWheelEvent, mouse_y, 40);
OFFSET(SDL_Surface, format, 4);
OFFSET(SDL_Surface, w, 8);
OFFSET(SDL_Surface, h, 12);
OFFSET(SDL_Surface, pitch, 16);
OFFSET(SDL_Surface, pixels, 24);
OFFSET(FT_FaceRec, glyph, 152);
OFFSET(FT_FaceRec, size, 160);
OFFSET(FT_GlyphSlotRec, bitmap, 152);
OFFSET(FT_GlyphSlotRec, bitmap.buffer, 168);
OFFSET(FT_GlyphSlotRec, bitmap.pixel_mode, 178);
OFFSET(FT_GlyphSlotRec, bitmap_left, 192);
OFFSET(FT_GlyphSlotRec, bitmap_top, 196);
CHECK(sizeof(hb_glyph_info_t) == 20 && sizeof(hb_glyph_position_t) == 20);
CHECK(sizeof(png_image) == 104);
OFFSET(png_image, format, 20);

CHECK(sizeof(SDL_DateTime) == 36);
OFFSET(SDL_DateTime, hour, 12);
OFFSET(SDL_DateTime, minute, 16);
CHECK(SDL_EVENT_WINDOW_SHOWN == 0x202 && SDL_EVENT_WINDOW_EXPOSED == 0x204);
CHECK(SDL_EVENT_WINDOW_RESIZED == 0x206 && SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED == 0x207);
CHECK(SDL_EVENT_WINDOW_RESTORED == 0x20b && SDL_EVENT_WINDOW_DISPLAY_CHANGED == 0x213);
CHECK(SDL_EVENT_WINDOW_DISPLAY_SCALE_CHANGED == 0x214 && SDL_PIXELFORMAT_XRGB8888 == 0x16161804);
CHECK(SDL_EVENT_WINDOW_HIDDEN == 0x203);
CHECK(SDL_EVENT_WINDOW_MINIMIZED == 0x209);
CHECK(SDL_EVENT_WINDOW_MOUSE_LEAVE == 0x20d);
CHECK(SDL_EVENT_WINDOW_FOCUS_LOST == 0x20f);
CHECK(SDL_EVENT_WINDOW_OCCLUDED == 0x216);
CHECK(SDL_EVENT_WILL_ENTER_BACKGROUND == 0x103);
CHECK(SDL_EVENT_DID_ENTER_BACKGROUND == 0x104);
OFFSET(SDL_KeyboardEvent, scancode, 24);
CHECK(sizeof(SDL_Scancode) == 4);
CHECK(sizeof(SDL_Keycode) == 4);
CHECK(sizeof(SDL_Keymod) == 2);
#include <sys/inotify.h>
#include <sys/eventfd.h>
#include <poll.h>
CHECK(sizeof(struct pollfd) == 8);
OFFSET(struct pollfd, events, 4);
OFFSET(struct pollfd, revents, 6);
CHECK(POLLIN == 1);
CHECK((IN_CLOEXEC | IN_NONBLOCK) == 0x80800);
CHECK((EFD_CLOEXEC | EFD_NONBLOCK) == 0x80800);
CHECK(SDL_EVENT_SYSTEM_THEME_CHANGED == 0x108);
CHECK(SDL_SYSTEM_THEME_LIGHT == 1);
CHECK(SDL_PEEKEVENT == 1);
CHECK(sizeof(struct inotify_event) == 16);
OFFSET(struct inotify_event, wd, 0);
OFFSET(struct inotify_event, len, 12);
CHECK((IN_MASK_ADD | IN_ONLYDIR | IN_DONT_FOLLOW | IN_DELETE_SELF | IN_MOVE_SELF) == 0x23000c00);
CHECK((IN_MASK_ADD | IN_ONLYDIR | IN_DELETE_SELF | IN_MOVE_SELF | IN_CREATE | IN_DELETE | IN_MOVED_TO | IN_MOVED_FROM) == 0x21000fc0);
CHECK((IN_CLOSE_WRITE | IN_ATTRIB) == 12);
#include <errno.h>
CHECK(ENOENT == 2);
CHECK((IN_MASK_ADD | IN_ONLYDIR | IN_DELETE_SELF | IN_MOVE_SELF | IN_DELETE | IN_MOVED_TO) == 0x21000e80);
CHECK(sizeof(hb_font_extents_t) == 48);
OFFSET(hb_font_extents_t, ascender, 0);
OFFSET(hb_font_extents_t, descender, 4);
OFFSET(hb_font_extents_t, line_gap, 8);
OFFSET(SDL_KeyboardEvent, windowID, 16);
OFFSET(SDL_KeyboardEvent, which, 20);
OFFSET(SDL_KeyboardEvent, scancode, 24);
OFFSET(SDL_KeyboardEvent, raw, 34);
OFFSET(SDL_KeyboardEvent, down, 36);
OFFSET(SDL_MouseMotionEvent, windowID, 16);
OFFSET(SDL_MouseMotionEvent, which, 20);
OFFSET(SDL_MouseButtonEvent, button, 24);
CHECK(SDL_EVENT_KEY_DOWN == 0x300 && SDL_EVENT_KEY_UP == 0x301 && SDLK_RETURN == 13 && SDLK_KP_ENTER == 0x40000058);
CHECK(SDL_PEEKEVENT == 1 && SDL_EVENT_WINDOW_HIDDEN == 0x203 && SDL_EVENT_WINDOW_DESTROYED == 0x219);
CHECK(SDL_EVENT_MOUSE_MOTION == 0x400 && SDL_EVENT_MOUSE_BUTTON_DOWN == 0x401 && SDL_EVENT_MOUSE_BUTTON_UP == 0x402 && SDL_EVENT_MOUSE_WHEEL == 0x403);
