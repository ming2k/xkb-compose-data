#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <xkbcommon/xkbcommon-compose.h>

static void check(struct xkb_context *ctx, const char *locale, const char *expected)
{
    struct xkb_compose_table *table = xkb_compose_table_new_from_locale(
        ctx, locale, XKB_COMPOSE_COMPILE_NO_FLAGS);
    if (!table) exit(1);
    struct xkb_compose_state *state = xkb_compose_state_new(table, XKB_COMPOSE_STATE_NO_FLAGS);
    if (!state) exit(1);
    xkb_compose_state_feed(state, XKB_KEY_dead_acute);
    if (xkb_compose_state_get_status(state) != XKB_COMPOSE_COMPOSING) exit(1);
    xkb_compose_state_feed(state, XKB_KEY_e);
    char text[32];
    if (xkb_compose_state_get_status(state) != XKB_COMPOSE_COMPOSED ||
        xkb_compose_state_get_utf8(state, text, sizeof text) <= 0 ||
        strcmp(text, expected) != 0) {
        fprintf(stderr, "%s: expected %s\n", locale, expected);
        exit(1);
    }
    xkb_compose_state_unref(state);
    xkb_compose_table_unref(table);
}

int main(void)
{
    struct xkb_context *ctx = xkb_context_new(XKB_CONTEXT_NO_FLAGS);
    if (!ctx) return 1;
    check(ctx, "C.UTF-8", "é");
    check(ctx, "en_US.UTF-8", "é");
    check(ctx, "zh_CN.UTF-8", "é");
    check(ctx, "pt_BR.UTF-8", "é");
    char path[4096];
    if (snprintf(path, sizeof path, "%s/.XCompose", getenv("HOME")) >= (int)sizeof path) return 1;
    FILE *file = fopen(path, "wx");
    if (!file) return 1;
    fputs("<dead_acute> <e> : \"custom\"\n", file);
    if (fclose(file)) return 1;
    check(ctx, "C.UTF-8", "custom");
    xkb_context_unref(ctx);
    return 0;
}
