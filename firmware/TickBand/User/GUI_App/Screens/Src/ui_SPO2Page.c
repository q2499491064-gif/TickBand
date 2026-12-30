/* TickBand, 2026-12-30. Adapted from OV-Watch. No SpO2 samples available. */
#include "../../ui.h"
#include "../Inc/ui_SPO2Page.h"

Page_t Page_SPO2 = {ui_SPO2Page_screen_init, ui_SPO2Page_screen_deinit, &ui_SPO2Page};
lv_obj_t *ui_SPO2Page;

void ui_SPO2Page_screen_init(void)
{
    lv_obj_t *notice;
    ui_SPO2Page = lv_obj_create(NULL);
    notice = lv_label_create(ui_SPO2Page);
    lv_obj_set_style_text_font(notice, &lv_font_montserrat_18, 0);
    lv_obj_set_style_text_align(notice, LV_TEXT_ALIGN_CENTER, 0);
    lv_label_set_text_static(notice, "SpO2\nNot supported");
    lv_obj_center(notice);
}

void ui_SPO2Page_screen_deinit(void)
{
}
