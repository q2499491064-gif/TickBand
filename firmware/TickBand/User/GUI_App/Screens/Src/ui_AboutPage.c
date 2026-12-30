/* TickBand, 2026-12-30. Adapted from the OV-Watch About page by No-Chicken. */
#include "../../ui.h"
#include "../Inc/ui_AboutPage.h"
#include "../../../../../tickband.h"

lv_obj_t *ui_AboutPage;
Page_t Page_About = {ui_AboutPage_screen_init, ui_AboutPage_screen_deinit, &ui_AboutPage};

static void about_row(int y, const char *key, const char *value)
{
    lv_obj_t *label = lv_label_create(ui_AboutPage);
    lv_obj_set_pos(label, 16, y);
    lv_obj_set_style_text_font(label, &lv_font_montserrat_14, 0);
    lv_obj_set_style_text_color(label, lv_color_hex(0x38BDB4), 0);
    lv_label_set_text_static(label, key);

    lv_obj_t *text = lv_label_create(ui_AboutPage);
    lv_obj_set_pos(text, 16, y + 18);
    lv_obj_set_style_text_font(text, &lv_font_montserrat_18, 0);
    lv_label_set_text_static(text, value);
}

void ui_AboutPage_screen_init(void)
{
    ui_AboutPage = lv_obj_create(NULL);
    lv_obj_set_style_pad_all(ui_AboutPage, 0, 0);
    about_row(10, "FIRMWARE", TB_BANNER);
    about_row(54, "MAINTAINER", TB_MAINTAINER);
    about_row(98, "MCU", "STM32F411CE");
    about_row(142, "SYSTEM", "FreeRTOS / LVGL");
    about_row(186, "BASED ON", TB_BASE);
    about_row(230, "ORIGINAL DESIGN", TB_ORIGINATOR);
}

void ui_AboutPage_screen_deinit(void)
{
}
