/* TickBand, 2026-12-30. Product identity shared by the two independent targets. */
#ifndef TICKBAND_H
#define TICKBAND_H

#define TB_PRODUCT       "TickBand"
#define TB_VERSION       "0.1.0"
#define TB_BANNER        TB_PRODUCT " V" TB_VERSION
#define TB_MAINTAINER    "q2499491064-gif"
#define TB_PROJECT_URL   "https://github.com/" TB_MAINTAINER "/" TB_PRODUCT
#define TB_BASE          "OV-Watch 2.4.5"
#define TB_ORIGINATOR    "No-Chicken"

/* The 24 px ASCII font used at startup advances by 12 px per character. */
#define TB_BANNER_X ((LCD_W - (sizeof(TB_BANNER) - 1U) * 12U) / 2U)

#endif
